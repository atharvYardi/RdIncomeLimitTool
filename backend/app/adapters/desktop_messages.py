"""User-facing strings aligned with rd_income_tool.main_window message boxes."""

from __future__ import annotations

from app.adapters.workflow import FetchCountyResult, ImportResult, PopulateResult


def import_messages(result: ImportResult, row_count: int) -> tuple[list[str], list[str]]:
    info: list[str] = []
    warnings: list[str] = []
    if not row_count:
        warnings.append(
            'No building rows were found.\n\n'
            'Expected compliance workbook(s) with a "Building Info" sheet '
            "(Building Address, City, State, ZIP)."
        )
        return info, warnings
    msg = (
        f"Files processed: {result.files_processed}\n"
        f"Imported {row_count} building row(s)."
    )
    if result.file_row_counts:
        msg += "\n\nPer file:"
        for name, n in result.file_row_counts.items():
            msg += f"\n  • {name}: {n}"
    info.append(msg)
    if result.skipped_dupes:
        info.append(
            f"Skipped {result.skipped_dupes} duplicate address(es) across files "
            "(same as Excel macro)."
        )
    if result.errors:
        warnings.append("Could not read:\n" + "\n".join(result.errors[:12]))
    return info, warnings


def fetch_county_messages(
    result: FetchCountyResult,
    row_count: int,
    updated: int,
) -> tuple[list[str], list[str]]:
    info: list[str] = []
    warnings: list[str] = []
    if not row_count:
        warnings.append("Import or add buildings first.")
        return info, warnings
    msg = f"Updated {updated} row(s) from Census / HUD."
    if result.unique_lookups < updated:
        msg += (
            f"\n\nUsed {result.unique_lookups} web lookup(s); "
            "identical buildings reused cached results."
        )
    if result.town_filter_hits:
        msg += f"\n\n{result.town_filter_hits} row(s) matched Filter by city -> County Town."
    if result.missing_hud:
        msg += (
            f"\n\n{result.missing_hud} row(s) still missing HUD Area Name "
            "(check network or address)."
        )
    if result.filter_source:
        msg += f"\n\nFilter source: {result.filter_source}"
    info.append(msg)
    return info, warnings


def map_voyager_messages(issues: list[str]) -> tuple[list[str], list[str]]:
    if issues:
        body = (
            "Some rows could not be mapped. Enter County Town where needed.\n\n"
            + "\n".join(issues[:12])
            + ("\n…" if len(issues) > 12 else "")
        )
        return [], [body]
    return ["Voyager HUD names and RD codes updated."], []


def populate_messages(result: PopulateResult, code_count: int) -> tuple[list[str], list[str]]:
    info: list[str] = [f"Loaded income limit data for {code_count} RD code(s)."]
    warnings: list[str] = []
    if result.rent_master_source:
        info[0] += f"\n\nIncome master: {result.rent_master_source}"
    if result.map_issues:
        warnings.append("Mapping notes:\n" + "\n".join(result.map_issues[:10]))
    if result.skipped:
        warnings.append("Skipped:\n" + "\n".join(result.skipped[:15]))
    return info, warnings


def generate_package_messages(path_label: str, skipped: list[str]) -> tuple[list[str], list[str]]:
    info = [f"Package saved:\n{path_label}"]
    warnings: list[str] = []
    if skipped:
        warnings.append("Skipped sections:\n" + "\n".join(skipped[:20]))
    return info, warnings
