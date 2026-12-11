/** Same label as rd_income_tool.home_codes.DUPLICATE_RENT_LIMIT */
export const DUPLICATE_RENT_LIMIT = 'DUPLICATE INC LIMIT';

export interface BuildingRow {
  address: string;
  city: string;
  state: string;
  zip: string;
  county: string;
  county_town: string;
  building_id: string;
  hud_area: string;
  voyager_hud: string;
  home_code: string;
}

export const COLUMN_LABELS: Record<string, string> = {
  address: 'Address',
  city: 'City',
  state: 'State Code',
  zip: 'ZIP',
  county: 'County Name',
  county_town: 'County Town',
  hud_area: 'HUD Area Name',
  voyager_hud: 'Voyager HUD Area',
  home_code: 'RD Code',
};

export const GRID_COLUMNS = [
  'address',
  'city',
  'state',
  'zip',
  'county',
  'county_town',
  'hud_area',
  'voyager_hud',
  'home_code',
] as const;

export type GridColumn = (typeof GRID_COLUMNS)[number];

export function rowCell(row: BuildingRow, col: GridColumn): string {
  return row[col] ?? '';
}

export function setRowCell(row: BuildingRow, col: GridColumn, value: string): void {
  row[col] = value;
}
