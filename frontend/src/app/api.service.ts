import { HttpClient, HttpErrorResponse, HttpHeaders, HttpResponse } from '@angular/common/http';
import { Injectable, inject } from '@angular/core';
import { Observable } from 'rxjs';
import { ManualContent } from './help-manual.component';
import { BuildingRow } from './models';
import { PackageDetails } from './package-details-dialog.component';

export interface ApiMessages {
  info_messages?: string[];
  warning_messages?: string[];
}

@Injectable({ providedIn: 'root' })
export class ApiService {
  private readonly http = inject(HttpClient);
  private sessionId = '';

  setSession(id: string): void {
    this.sessionId = id;
  }

  private headers(): HttpHeaders {
    return new HttpHeaders({ 'X-Session-Id': this.sessionId });
  }

  createSession(): Observable<{ session_id: string }> {
    return this.http.post<{ session_id: string }>('/api/session', {});
  }

  getBuildings(): Observable<{ rows: BuildingRow[] }> {
    return this.http.get<{ rows: BuildingRow[] }>('/api/buildings', { headers: this.headers() });
  }

  saveBuildings(rows: BuildingRow[]): Observable<{ rows: BuildingRow[] }> {
    return this.http.put<{ rows: BuildingRow[] }>(
      '/api/buildings',
      { rows },
      { headers: this.headers() },
    );
  }

  clearBuildings(): Observable<{ cleared: boolean }> {
    return this.http.post<{ cleared: boolean }>('/api/buildings/clear', null, {
      headers: this.headers(),
    });
  }

  importFiles(files: File[]): Observable<ImportResponse> {
    const form = new FormData();
    for (const f of files) {
      form.append('files', f, f.name);
    }
    return this.http.post<ImportResponse>('/api/buildings/import', form, {
      headers: this.headers(),
    });
  }

  fetchCounty(): Observable<FetchCountyResponse> {
    return this.http.post<FetchCountyResponse>('/api/county/fetch', null, {
      headers: this.headers(),
    });
  }

  mapVoyager(): Observable<MapVoyagerResponse> {
    return this.http.post<MapVoyagerResponse>('/api/voyager/map', null, {
      headers: this.headers(),
    });
  }

  populateRent(): Observable<PopulateResponse> {
    return this.http.post<PopulateResponse>('/api/rent/populate', null, {
      headers: this.headers(),
    });
  }

  rentPreview(code: string): Observable<RentPreviewResponse> {
    return this.http.get<RentPreviewResponse>(`/api/rent/preview/${encodeURIComponent(code)}`, {
      headers: this.headers(),
    });
  }

  generatePackage(details?: PackageDetails): Observable<HttpResponse<Blob>> {
    return this.http.post('/api/package/generate', details ?? null, {
      headers: this.headers(),
      responseType: 'blob',
      observe: 'response',
    });
  }

  packageLastMeta(): Observable<PackageMetaResponse> {
    return this.http.get<PackageMetaResponse>('/api/package/last-meta', {
      headers: this.headers(),
    });
  }

  getManual(): Observable<ManualContent> {
    return this.http.get<ManualContent>('/api/help/manual');
  }

  health(): Observable<{ status: string }> {
    return this.http.get<{ status: string }>('/api/health');
  }

  static formatError(err: unknown): string {
    if (err instanceof HttpErrorResponse) {
      if (err.status === 0) {
        return 'Cannot reach the server. Is the backend running?';
      }
      const d = err.error;
      if (err.error instanceof Blob) {
        return `Request failed (${err.status})`;
      }
      if (typeof d === 'string') {
        return d;
      }
      if (d?.detail) {
        if (typeof d.detail === 'string') {
          return d.detail;
        }
        if (d.detail.message) {
          return String(d.detail.message);
        }
        return JSON.stringify(d.detail);
      }
      return `Request failed (${err.status})`;
    }
    return String(err);
  }
}

export interface ImportResponse extends ApiMessages {
  rows: BuildingRow[];
  files_processed: number;
  file_row_counts: Record<string, number>;
  skipped_dupes: number;
  errors: string[];
}

export interface FetchCountyResponse extends ApiMessages {
  rows: BuildingRow[];
  updated: number;
  unique_lookups: number;
  town_filter_hits: number;
  missing_hud: number;
  filter_source: string;
}

export interface MapVoyagerResponse extends ApiMessages {
  rows: BuildingRow[];
  issues: string[];
}

export interface PopulateResponse extends ApiMessages {
  home_codes: string[];
  skipped: string[];
  map_issues: string[];
  rent_master_source: string;
}

export interface PackageMetaResponse extends ApiMessages {
  filename: string;
  skipped: string[];
}

export interface RentPreviewResponse {
  code: string;
  columns: string[];
  rows: Record<string, unknown>[];
}
