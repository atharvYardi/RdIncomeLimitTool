"""Mirrors main_window.py workflows — calls rd_income_tool only."""

from __future__ import annotations

import shutil
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from rd_income_tool.compliance_import import import_building_folder
from rd_income_tool.config import sharepoint_force_refresh
from rd_income_tool.county_lookup import CountyLookupService
from rd_income_tool.filter_mapping import FilterMapper
from rd_income_tool.home_codes import BuildingRow, assign_home_codes
from rd_income_tool.config import DEFAULT_PKG_NAME
from rd_income_tool.master_income import MasterIncomeService
from rd_income_tool.package_sql import generate_package


@dataclass
class ImportResult:
    rows: list[BuildingRow] = field(default_factory=list)
    files_processed: int = 0
    file_row_counts: dict[str, int] = field(default_factory=dict)
    skipped_dupes: int = 0
    errors: list[str] = field(default_factory=list)


@dataclass
class FetchCountyResult:
    updated: int = 0
    unique_lookups: int = 0
    town_filter_hits: int = 0
    missing_hud: int = 0
    filter_source: str = ""


@dataclass
class MapVoyagerResult:
    issues: list[str] = field(default_factory=list)


@dataclass
class PopulateResult:
    rent_by_code: dict[str, pd.DataFrame] = field(default_factory=dict)
    skipped: list[str] = field(default_factory=list)
    map_issues: list[str] = field(default_factory=list)
    rent_master_source: str = ""


@dataclass
class GeneratePackageResult:
    sql: str = ""
    skipped: list[str] = field(default_factory=list)
    filename: str = DEFAULT_PKG_NAME


class RdIncomeWorkflow:
    def __init__(self) -> None:
        self.rows: list[BuildingRow] = []
        self.rent_by_code: dict[str, pd.DataFrame] = {}
        self.last_package_skipped: list[str] = []
        self.last_package_filename: str = DEFAULT_PKG_NAME
        self._lookup = CountyLookupService()
        self._filter = FilterMapper()
        self._master = MasterIncomeService()

    def clear(self) -> None:
        self.rows = []
        self.rent_by_code = {}
        self.last_package_skipped = []

    def import_from_directory(self, folder: Path) -> ImportResult:
        summary = import_building_folder(folder)
        self.rows = list(summary.rows)
        self.rent_by_code = {}
        return ImportResult(
            rows=self.rows,
            files_processed=summary.files_processed,
            file_row_counts=dict(summary.file_row_counts),
            skipped_dupes=summary.skipped_dupes,
            errors=list(summary.errors),
        )

    def import_uploaded_files(self, paths: list[Path]) -> ImportResult:
        tmp = Path(tempfile.mkdtemp(prefix="rd_income_import_"))
        try:
            for src in paths:
                shutil.copy2(src, tmp / src.name)
            return self.import_from_directory(tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def import_uploaded_zip(self, zip_path: Path) -> ImportResult:
        tmp = Path(tempfile.mkdtemp(prefix="rd_income_zip_"))
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(tmp)
            return self.import_from_directory(tmp)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def set_rows(self, rows: list[BuildingRow]) -> None:
        self.rows = rows

    def fetch_county_hud(self) -> FetchCountyResult:
        updated = town_filter_hits = 0
        self._filter.ensure_loaded()
        for row in self.rows:
            if not row.has_address():
                continue
            county, hud = self._lookup.lookup_row(
                row.address, row.city, row.state, row.zip
            )
            if county:
                row.county = county
            if hud:
                row.hud_area = hud
            town_hit = self._filter.resolve_from_city(row.state, row.city)
            if not town_hit and (row.county_town or "").strip():
                town_hit = self._filter.resolve_from_county_town(
                    row.state, row.county_town
                )
            if town_hit:
                row.county_town = town_hit.county_town
                if town_hit.county_name:
                    row.county = town_hit.county_name
                row.hud_area = town_hit.hud_area_name
                row.voyager_hud = town_hit.voyager_hud
                town_filter_hits += 1
            updated += 1
        self._apply_voyager_and_codes()
        missing_hud = sum(
            1 for r in self.rows if r.has_address() and not (r.hud_area or "").strip()
        )
        return FetchCountyResult(
            updated=updated,
            unique_lookups=self._lookup.unique_lookup_count,
            town_filter_hits=town_filter_hits,
            missing_hud=missing_hud,
            filter_source=self._filter.source_label or "",
        )

    def _apply_voyager_and_codes(self) -> None:
        for row in self.rows:
            if not row.county and not row.county_town:
                continue
            prior_voy = (row.voyager_hud or "").strip()
            res = self._filter.map_row(
                row.state, row.county, row.county_town, row.hud_area
            )
            if res.ok:
                row.voyager_hud = res.voyager_hud
                if res.hud_area_name:
                    row.hud_area = res.hud_area_name
            elif not prior_voy or prior_voy == "NOT FOUND":
                row.voyager_hud = res.voyager_hud
                if res.hud_area_name and not (row.hud_area or "").strip():
                    row.hud_area = res.hud_area_name
        assign_home_codes(self.rows)

    def map_voyager(self) -> MapVoyagerResult:
        self._filter.ensure_loaded()
        issues: list[str] = []
        for i, row in enumerate(self.rows, start=1):
            if not row.county and not row.county_town:
                continue
            res = self._filter.map_row(
                row.state, row.county, row.county_town, row.hud_area
            )
            row.voyager_hud = res.voyager_hud
            if res.hud_area_name and not (row.hud_area or "").strip():
                row.hud_area = res.hud_area_name
            if res.message and not res.ok:
                issues.append(f"Row {i}: {res.message}")
        assign_home_codes(self.rows)
        return MapVoyagerResult(issues=issues)

    def _sync_rows_from_filter_before_populate(self) -> list[str]:
        issues: list[str] = []
        self._filter.ensure_loaded()
        for i, row in enumerate(self.rows, start=1):
            if not row.has_address():
                continue
            if not (row.voyager_hud or "").strip() or row.voyager_hud == "NOT FOUND":
                town_hit = self._filter.resolve_from_city(row.state, row.city)
                if not town_hit and (row.county_town or "").strip():
                    town_hit = self._filter.resolve_from_county_town(
                        row.state, row.county_town
                    )
                if town_hit:
                    row.county_town = town_hit.county_town
                    if town_hit.county_name:
                        row.county = town_hit.county_name
                    row.hud_area = town_hit.hud_area_name
                    row.voyager_hud = town_hit.voyager_hud
            res = self._filter.map_row(
                row.state, row.county, row.county_town, row.hud_area
            )
            if res.ok:
                row.voyager_hud = res.voyager_hud
                if res.hud_area_name:
                    row.hud_area = res.hud_area_name
            elif not (row.voyager_hud or "").strip() or row.voyager_hud == "NOT FOUND":
                if (row.county or "").strip() or (row.county_town or "").strip():
                    issues.append(
                        f"Row {i}: no filter match for county/town "
                        "(check County Name or County Town)"
                    )
        assign_home_codes(self.rows)
        return issues

    def populate_rent(self) -> PopulateResult:
        map_issues = self._sync_rows_from_filter_before_populate()
        refresh = sharepoint_force_refresh()
        self._master.ensure_loaded(refresh=refresh)
        data, skipped = self._master.populate_for_rows(self.rows)
        self.rent_by_code = data
        return PopulateResult(
            rent_by_code=data,
            skipped=list(skipped),
            map_issues=map_issues,
            rent_master_source=self._master.source_label or "",
        )

    def generate_pkg(self) -> GeneratePackageResult:
        sql, skip = generate_package(self.rows, self.rent_by_code, save_path=None)
        result = GeneratePackageResult(sql=sql, skipped=list(skip), filename=DEFAULT_PKG_NAME)
        self.last_package_skipped = list(skip)
        self.last_package_filename = result.filename
        return result

    def rent_codes(self) -> list[str]:
        return sorted(k for k in self.rent_by_code if not k.startswith("_"))

    def rent_preview(self, code: str) -> pd.DataFrame | None:
        return self.rent_by_code.get(code)
