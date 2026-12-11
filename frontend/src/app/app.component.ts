import { CommonModule } from '@angular/common';
import { Component, OnInit, inject } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { finalize, switchMap } from 'rxjs/operators';
import {
  ApiService,
  FetchCountyResponse,
  ImportResponse,
  MapVoyagerResponse,
  PopulateResponse,
} from './api.service';
import { HelpManualComponent } from './help-manual.component';
import { PackageDetails, PackageDetailsDialogComponent } from './package-details-dialog.component';
import {
  BuildingRow,
  COLUMN_LABELS,
  DUPLICATE_RENT_LIMIT,
  GRID_COLUMNS,
  GridColumn,
  rowCell,
  setRowCell,
} from './models';
import { YARDI_LOGO_WHITE_DATA_URL } from './yardi-logo';

/** Code-dropdown value meaning "every building except duplicates". */
const UNIQUE_FILTER = '__unique__';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, HelpManualComponent, PackageDetailsDialogComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss',
})
export class AppComponent implements OnInit {
  private readonly api = inject(ApiService);

  readonly title = 'RD Income Limit Package Generator';
  readonly appSubtitle =
    'Import buildings, map Voyager RD filter, populate USDA RD income limits (2020–2026), and export SQL packages.';
  readonly tabBuilding = 'Building & Voyager Mapping';
  readonly tabIncome = 'Income Limits & Package';
  readonly rentSheetTitle = 'RD income limit sheet (2020–2026)';
  readonly rentSheetSubtitle =
    'Preview limits by RD code before generating the Voyager package. Use the RD Code dropdown when several metro areas apply.';

  footerStatus = 'Ready | System is ready for your next action.';
  footerStatusTone: 'ready' | 'busy' | 'error' = 'ready';
  readonly columnLabels = COLUMN_LABELS;
  readonly gridColumns = GRID_COLUMNS;

  tabIndex = 0;
  busy = false;
  backendOk = false;

  statusMessage = '';
  errorMessage = '';
  infoMessages: string[] = [];
  warningMessages: string[] = [];

  manualOpen = false;
  packageDialogOpen = false;
  readonly packageFileName = 'ss_RD_Insert_Income_Limits.pkg';

  /** Embedded PNG so the header logo shows without relying on assets or the API. */
  readonly logoUrl = YARDI_LOGO_WHITE_DATA_URL;

  rows: BuildingRow[] = [];
  searchText = '';
  filterState = '';
  filterHomeCode = '';
  sortCol: string | null = null;
  sortReverse = false;

  homeCodes: string[] = [];
  selectedCode = '';
  rentColumns: string[] = [];
  rentRows: Record<string, unknown>[] = [];

  ngOnInit(): void {
    this.api.health().subscribe({
      next: () => (this.backendOk = true),
      error: () => (this.backendOk = false),
    });
    this.api.createSession().subscribe({
      next: (s) => {
        this.api.setSession(s.session_id);
        this.infoMessages = [];
      },
      error: (e) => this.showError(ApiService.formatError(e)),
    });
  }

  get displayInfoMessages(): string[] {
    return this.infoMessages.filter((m) => !/^session ready\.?$/i.test(m.trim()));
  }

  get successBanner(): string | null {
    if (this.statusMessage || this.errorMessage) {
      return null;
    }
    const msgs = this.displayInfoMessages;
    return msgs.length ? msgs.join(' ') : null;
  }

  get buildingStats(): { total: number; mapped: number; readyExport: number } {
    const total = this.rows.length;
    const mapped = this.rows.filter((r) => this.rowStatus(r) === 'mapped').length;
    const readyExport = mapped;
    return { total, mapped, readyExport };
  }

  get stateFilterOptions(): string[] {
    return [...new Set(this.rows.map((r) => r.state.trim()).filter(Boolean))].sort();
  }

  get homeCodeFilterOptions(): string[] {
    return [...new Set(this.rows.map((r) => r.home_code.trim()).filter(Boolean))].sort();
  }

  get filteredRows(): BuildingRow[] {
    const q = this.searchText.trim().toLowerCase();
    let list = [...this.rows];
    if (q) {
      list = list.filter((r) =>
        GRID_COLUMNS.some((c) => rowCell(r, c).toLowerCase().includes(q)),
      );
    }
    if (this.filterState) {
      list = list.filter((r) => r.state === this.filterState);
    }
    if (this.filterHomeCode === UNIQUE_FILTER) {
      list = list.filter((r) => (r.home_code || '').trim() !== DUPLICATE_RENT_LIMIT);
    } else if (this.filterHomeCode) {
      list = list.filter((r) => r.home_code === this.filterHomeCode);
    }
    if (this.sortCol) {
      const col = this.sortCol as GridColumn;
      const rev = this.sortReverse ? -1 : 1;
      list.sort((a, b) => {
        const av = rowCell(a, col).toLowerCase();
        const bv = rowCell(b, col).toLowerCase();
        return av.localeCompare(bv) * rev;
      });
    }
    return list;
  }

  openHelp(): void {
    this.manualOpen = true;
  }

  setTab(i: number): void {
    this.tabIndex = i;
  }

  onSort(col: string): void {
    if (this.sortCol === col) {
      this.sortReverse = !this.sortReverse;
    } else {
      this.sortCol = col;
      this.sortReverse = false;
    }
  }

  isDuplicateRow(row: BuildingRow): boolean {
    return (row.home_code || '').trim() === DUPLICATE_RENT_LIMIT;
  }

  rowStatus(row: BuildingRow): 'mapped' | 'review' {
    const code = (row.home_code || '').trim();
    if (!code || code === DUPLICATE_RENT_LIMIT) {
      return 'review';
    }
    return 'mapped';
  }

  clearTableFilters(): void {
    this.searchText = '';
    this.filterState = '';
    this.filterHomeCode = '';
  }

  onFileSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const files = input.files ? Array.from(input.files) : [];
    input.value = '';
    if (!files.length) {
      return;
    }
    this.runOp('Importing compliance data…', () => this.api.importFiles(files), (res: ImportResponse) => {
      this.rows = res.rows;
      this.homeCodes = [];
      this.selectedCode = '';
      this.rentColumns = [];
      this.rentRows = [];
      this.applyMessages(res.rows.length ? ['Buildings Listed.'] : (res.info_messages ?? []), res.warning_messages ?? []);
    });
  }

  persistGridEdits(): void {
    if (!this.rows.length || this.busy) {
      return;
    }
    this.api.saveBuildings(this.rows).subscribe({
      error: (e) => this.showError(ApiService.formatError(e)),
    });
  }

  onCellBlur(): void {
    this.persistGridEdits();
  }

  fetchCounty(): void {
    if (!this.rows.length) {
      this.showError('Import or add buildings first.');
      return;
    }
    this.persistGridEdits();
    this.runOp('Fetching county / HUD information…', () => this.api.fetchCounty(), (res: FetchCountyResponse) => {
      this.rows = res.rows;
      this.filterHomeCode = UNIQUE_FILTER; // show unique buildings by default after a fetch
      this.applyMessages(res.info_messages ?? [], res.warning_messages ?? []);
    });
  }

  mapVoyager(): void {
    if (!this.rows.length) {
      this.showError('No rows to map.');
      return;
    }
    this.persistGridEdits();
    this.runOp('Mapping Voyager data…', () => this.api.mapVoyager(), (res: MapVoyagerResponse) => {
      this.rows = res.rows;
      this.applyMessages(res.info_messages ?? [], res.warning_messages ?? []);
    });
  }

  populateRent(): void {
    if (!this.rows.length) {
      this.showError('No building rows.');
      return;
    }
    this.persistGridEdits();
    this.runOp('Populating income limits…', () => this.api.populateRent(), (res: PopulateResponse) => {
      this.homeCodes = res.home_codes;
      if (this.homeCodes.length) {
        this.selectedCode = this.homeCodes[0];
        this.loadPreview(this.selectedCode);
        this.setTab(1);
      }
      this.applyMessages(res.info_messages ?? [], res.warning_messages ?? []);
    });
  }

  onCodeChange(): void {
    if (this.selectedCode) {
      this.loadPreview(this.selectedCode);
    }
  }

  loadPreview(code: string): void {
    this.api.rentPreview(code).subscribe({
      next: (p) => {
        this.rentColumns = p.columns;
        this.rentRows = p.rows;
      },
      error: (e) => this.showError(ApiService.formatError(e)),
    });
  }

  /** "Generate Package" button: asks for the package details first. */
  generatePackage(): void {
    if (this.busy) {
      return;
    }
    if (!this.homeCodes.length) {
      this.showError('Run Populate Template first.');
      return;
    }
    this.packageDialogOpen = true;
  }

  onPackageDetails(details: PackageDetails): void {
    this.packageDialogOpen = false;
    this.runGeneratePackage(details);
  }

  private runGeneratePackage(details: PackageDetails): void {
    this.persistGridEdits();
    if (this.busy) {
      return;
    }
    this.busy = true;
    this.statusMessage = 'Generating package…';
    this.setFooterBusy('Generate Package');
    this.errorMessage = '';
    this.api
      .generatePackage(details)
      .pipe(
        switchMap((resp) => {
          const blob = resp.body;
          const name =
            resp.headers.get('X-Package-Filename') || 'ss_RD_Insert_Income_Limits.pkg';
          if (blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = name;
            a.click();
            URL.revokeObjectURL(url);
          }
          return this.api.packageLastMeta();
        }),
        finalize(() => (this.busy = false)),
      )
      .subscribe({
        next: (meta) => {
          this.statusMessage = '';
          this.setFooterComplete('Generate Package');
          this.applyMessages(meta.info_messages ?? [], meta.warning_messages ?? []);
        },
        error: (e) => {
          this.statusMessage = '';
          this.setFooterFailed('Generate Package');
          this.showError(ApiService.formatError(e));
        },
      });
  }

  clearAll(): void {
    if (this.rows.length && !confirm('Clear all building rows and income limit data?')) {
      return;
    }
    this.runOp('Clearing…', () => this.api.clearBuildings(), () => {
      this.rows = [];
      this.homeCodes = [];
      this.selectedCode = '';
      this.rentColumns = [];
      this.rentRows = [];
      this.applyMessages(['Cleared.'], []);
    });
  }

  private runOp<T>(
    label: string,
    call: () => import('rxjs').Observable<T>,
    onOk: (v: T) => void,
  ): void {
    if (this.busy) {
      return;
    }
    this.busy = true;
    this.statusMessage = label;
    this.setFooterBusy(label);
    this.errorMessage = '';
    call()
      .pipe(finalize(() => (this.busy = false)))
      .subscribe({
        next: (v) => {
          this.statusMessage = '';
          onOk(v);
          this.setFooterComplete(label);
        },
        error: (e) => {
          this.statusMessage = '';
          this.setFooterFailed(label);
          this.showError(ApiService.formatError(e));
        },
      });
  }

  private setFooterBusy(label: string): void {
    this.footerStatusTone = 'busy';
    this.footerStatus = `${label}…`;
  }

  private setFooterComplete(label: string): void {
    this.footerStatusTone = 'ready';
    this.footerStatus = `${label} complete`;
  }

  private setFooterFailed(label: string): void {
    this.footerStatusTone = 'error';
    this.footerStatus = `${label} failed`;
  }

  private applyMessages(info: string[], warnings: string[]): void {
    this.infoMessages = info.filter(Boolean);
    this.warningMessages = warnings.filter(Boolean);
    this.errorMessage = '';
  }

  private showError(msg: string): void {
    this.errorMessage = msg;
    this.infoMessages = [];
    this.warningMessages = [];
  }

  cellValue(row: BuildingRow, col: string): string {
    return rowCell(row, col as GridColumn);
  }

  setCell(row: BuildingRow, col: string, value: string): void {
    setRowCell(row, col as GridColumn, value);
  }

  formatRentCell(v: unknown): string {
    if (v == null) {
      return '';
    }
    return String(v);
  }

  isNumericRentColumn(col: string): boolean {
    const c = col.toLowerCase().replace(/\s+/g, '_');
    return c === 'year' || /^climit\d/i.test(c) || /^limit/i.test(c);
  }

  /** Friendly header: CLIMIT1 -> "1 Person Limit", CLIMIT2 -> "2 Person Limit". */
  rentColumnLabel(col: string): string {
    const m = /^climit\s*_?(\d+)$/i.exec(col.trim());
    if (m) {
      return `${m[1]} Person Limit`;
    }
    if (/[_]/.test(col) && col === col.toLowerCase()) {
      return col.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());
    }
    return col;
  }

  /** The first limit column gets a divider after the date / area columns. */
  isRentGroupStart(col: string): boolean {
    return /^climit\s*_?1$/i.test(col.trim());
  }

  isWideRentColumn(col: string): boolean {
    return /metro|effective date|expiration/i.test(col);
  }
}
