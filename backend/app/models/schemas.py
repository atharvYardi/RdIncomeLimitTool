from typing import Any

from pydantic import BaseModel, Field


class BuildingRowModel(BaseModel):
    address: str = ""
    city: str = ""
    state: str = ""
    zip: str = ""
    county: str = ""
    county_town: str = ""
    building_id: str = ""
    hud_area: str = ""
    voyager_hud: str = ""
    home_code: str = ""


class SessionCreated(BaseModel):
    session_id: str


class BuildingsResponse(BaseModel):
    rows: list[BuildingRowModel]


class ReplaceBuildingsRequest(BaseModel):
    rows: list[BuildingRowModel]


class ImportResponse(BaseModel):
    rows: list[BuildingRowModel]
    files_processed: int = 0
    file_row_counts: dict[str, int] = Field(default_factory=dict)
    skipped_dupes: int = 0
    errors: list[str] = Field(default_factory=list)
    info_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class FetchCountyResponse(BaseModel):
    rows: list[BuildingRowModel]
    updated: int
    unique_lookups: int
    town_filter_hits: int
    missing_hud: int
    filter_source: str = ""
    info_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class MapVoyagerResponse(BaseModel):
    rows: list[BuildingRowModel]
    issues: list[str] = Field(default_factory=list)
    info_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class PopulateResponse(BaseModel):
    home_codes: list[str]
    skipped: list[str] = Field(default_factory=list)
    map_issues: list[str] = Field(default_factory=list)
    rent_master_source: str = ""
    info_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class PackageMetaResponse(BaseModel):
    filename: str
    skipped: list[str] = Field(default_factory=list)
    info_messages: list[str] = Field(default_factory=list)
    warning_messages: list[str] = Field(default_factory=list)


class RentPreviewResponse(BaseModel):
    code: str
    columns: list[str]
    rows: list[dict[str, Any]]
