const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface SearchResult {
  id: string;
  full_address?: string;
  parcel_number?: string;
  cadastral_area_name?: string;
  land_use?: string;
  area_m2?: number;
}

export interface ReportSummary {
  id: string;
  input_address: string | null;
  input_parcel_number: string | null;
  input_cadastral_area: string | null;
  parcel_id: string | null;
  status: 'PENDING' | 'PROCESSING' | 'COMPLETED' | 'ERROR';
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface ReportDetail {
  id: string;
  status: string;
  report_json: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export async function searchAddresses(q: string): Promise<SearchResult[]> {
  const res = await fetch(`${API_BASE}/api/v1/search/address?q=${encodeURIComponent(q)}`);
  if (!res.ok) throw new Error(`Address search failed: ${res.statusText}`);
  return res.json();
}

export async function searchParcels(q: string): Promise<SearchResult[]> {
  const res = await fetch(`${API_BASE}/api/v1/search/parcel?q=${encodeURIComponent(q)}`);
  if (!res.ok) throw new Error(`Parcel search failed: ${res.statusText}`);
  return res.json();
}

export async function createReport(params: {
  input_address?: string;
  input_parcel_number?: string;
  input_cadastral_area?: string;
}): Promise<ReportSummary> {
  const res = await fetch(`${API_BASE}/api/v1/reports/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Report creation failed: ${res.statusText}`);
  }
  return res.json();
}

export async function getReport(reportId: string): Promise<ReportSummary> {
  const res = await fetch(`${API_BASE}/api/v1/reports/${reportId}`);
  if (!res.ok) throw new Error(`Report not found: ${res.statusText}`);
  return res.json();
}

export async function getReportDetail(reportId: string): Promise<ReportDetail> {
  const res = await fetch(`${API_BASE}/api/v1/reports/${reportId}/json`);
  if (!res.ok) throw new Error(`Report JSON not available: ${res.statusText}`);
  return res.json();
}

export function getReportPdfUrl(reportId: string): string {
  return `${API_BASE}/api/v1/reports/${reportId}/pdf`;
}
