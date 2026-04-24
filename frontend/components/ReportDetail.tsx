'use client';

import { useState, useEffect } from 'react';
import { getReport, getReportDetail, getReportPdfUrl, ReportSummary, ReportDetail } from '@/lib/api';

interface ReportDetailProps {
  reportId: string;
}

function SeverityBadge({ severity }: { severity: string }) {
  const colors: Record<string, string> = {
    CRITICAL: 'bg-red-100 text-red-700 border-red-200',
    WARNING: 'bg-yellow-100 text-yellow-700 border-yellow-200',
    INFO: 'bg-blue-100 text-blue-700 border-blue-200',
    NONE: 'bg-gray-100 text-gray-600 border-gray-200',
  };
  return (
    <span className={`px-2 py-0.5 rounded border text-xs font-medium ${colors[severity] || colors.NONE}`}>
      {severity}
    </span>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="mb-6">
      <h3 className="text-base font-semibold text-gray-700 border-b pb-1 mb-3">{title}</h3>
      {children}
    </div>
  );
}

function InfoRow({ label, value }: { label: string; value: unknown }) {
  const display = value === null || value === undefined ? (
    <span className="text-gray-400 italic">N/A</span>
  ) : (
    <span className="text-gray-800">{String(value)}</span>
  );
  return (
    <div className="flex gap-2 py-1 border-b border-gray-50">
      <span className="text-gray-500 text-sm w-44 shrink-0">{label}</span>
      <span className="text-sm">{display}</span>
    </div>
  );
}

export default function ReportDetailComponent({ reportId }: ReportDetailProps) {
  const [summary, setSummary] = useState<ReportSummary | null>(null);
  const [detail, setDetail] = useState<ReportDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let interval: NodeJS.Timeout;

    async function fetchData() {
      try {
        const s = await getReport(reportId);
        setSummary(s);
        if (s.status === 'COMPLETED') {
          const d = await getReportDetail(reportId);
          setDetail(d);
          clearInterval(interval);
        } else if (s.status === 'ERROR') {
          clearInterval(interval);
        }
      } catch (err: unknown) {
        setError(err instanceof Error ? err.message : 'Failed to load report');
        clearInterval(interval);
      } finally {
        setLoading(false);
      }
    }

    fetchData();
    interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, [reportId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center p-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mr-3" />
        <span className="text-gray-600">Loading report…</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg p-6">
        Error: {error}
      </div>
    );
  }

  if (!summary) return null;

  const rj = detail?.report_json as Record<string, unknown> | null;
  const statusColors: Record<string, string> = {
    COMPLETED: 'bg-green-100 text-green-700',
    PROCESSING: 'bg-blue-100 text-blue-700',
    PENDING: 'bg-gray-100 text-gray-600',
    ERROR: 'bg-red-100 text-red-700',
  };

  return (
    <div className="bg-white rounded-xl shadow p-6">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h2 className="text-xl font-bold text-gray-900">Due-Diligence Report</h2>
          <p className="text-sm text-gray-500 mt-1 font-mono">{reportId}</p>
        </div>
        <span className={`px-3 py-1 rounded-full text-sm font-medium ${statusColors[summary.status] || 'bg-gray-100'}`}>
          {summary.status}
        </span>
      </div>

      {summary.status === 'PROCESSING' || summary.status === 'PENDING' ? (
        <div className="flex items-center gap-3 p-4 bg-blue-50 rounded-lg">
          <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-blue-600" />
          <span className="text-blue-700">Report is being generated…</span>
        </div>
      ) : null}

      {summary.error_message && (
        <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg p-4 mb-4">
          Error: {summary.error_message}
        </div>
      )}

      {rj && (
        <>
          {/* Property identification */}
          {(() => {
            const propId = rj.property_identification as Record<string, unknown> | undefined;
            return propId ? (
              <Section title="Property Identification">
                <InfoRow label="Found" value={propId.found ? '✓ Yes' : '✗ Not found'} />
                <InfoRow label="Parcel number" value={propId.parcel_number} />
                <InfoRow label="Cadastral area" value={propId.cadastral_area} />
                {propId.note && (
                  <p className="text-sm text-yellow-700 bg-yellow-50 rounded p-2 mt-2">{String(propId.note)}</p>
                )}
              </Section>
            ) : null;
          })()}

          {/* Parcel info */}
          {(() => {
            const p = rj.parcel as Record<string, unknown> | undefined;
            return p && Object.keys(p).length > 0 ? (
              <Section title="Parcel Details">
                <InfoRow label="Parcel number" value={p.parcel_number} />
                <InfoRow label="Area (m²)" value={p.area_m2} />
                <InfoRow label="Land use" value={p.land_use} />
                <InfoRow label="Land use code" value={p.land_use_code} />
              </Section>
            ) : null;
          })()}

          {/* Zoning */}
          {(() => {
            const z = rj.zoning as Record<string, unknown> | undefined;
            const zones = (z?.zones as unknown[]) || [];
            return (
              <Section title="Zoning">
                {zones.length === 0 ? (
                  <p className="text-gray-500 text-sm italic">No zoning data available.</p>
                ) : (
                  <div className="space-y-2">
                    {zones.slice(0, 10).map((zone: unknown, i: number) => {
                      const zr = zone as Record<string, unknown>;
                      return (
                        <div key={i} className="flex items-center gap-3 text-sm p-2 bg-gray-50 rounded">
                          <span className="font-mono font-bold text-blue-700 w-12">{String(zr.zone_code || '?')}</span>
                          <span className="text-gray-700">{String(zr.zone_name || '')}</span>
                          <span className="text-gray-500 text-xs">{String(zr.zone_category || '')}</span>
                        </div>
                      );
                    })}
                    {zones.length > 10 && <p className="text-xs text-gray-500">…and {zones.length - 10} more zones</p>}
                  </div>
                )}
              </Section>
            );
          })()}

          {/* Territorial limits */}
          {(() => {
            const tl = rj.territorial_limits as Record<string, unknown> | undefined;
            const limits = (tl?.limits as unknown[]) || [];
            return (
              <Section title="Territorial Limits">
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-sm text-gray-500">Maximum severity:</span>
                  <SeverityBadge severity={String(tl?.max_severity || 'NONE')} />
                </div>
                {limits.length === 0 ? (
                  <p className="text-gray-500 text-sm italic">No planning limits found.</p>
                ) : (
                  <div className="space-y-2">
                    {limits.map((lim: unknown, i: number) => {
                      const lr = lim as Record<string, unknown>;
                      return (
                        <div key={i} className="flex items-start gap-3 text-sm p-2 bg-gray-50 rounded">
                          <SeverityBadge severity={String(lr.severity || 'INFO')} />
                          <div>
                            <p className="font-medium text-gray-800">{String(lr.limit_name || lr.limit_type || 'Unknown')}</p>
                            {lr.description && <p className="text-gray-500 text-xs">{String(lr.description)}</p>}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                )}
              </Section>
            );
          })()}

          {/* Buildability */}
          {(() => {
            const b = rj.buildability_assessment as Record<string, unknown> | undefined;
            return b ? (
              <Section title="Buildability Assessment">
                <div className="p-4 rounded-lg border mb-3" style={{
                  background: b.is_buildable === true ? '#f0fdf4' : b.is_buildable === false ? '#fff1f2' : '#f9fafb',
                  borderColor: b.is_buildable === true ? '#86efac' : b.is_buildable === false ? '#fecdd3' : '#e5e7eb',
                }}>
                  <p className="font-semibold text-lg">
                    {b.is_buildable === true ? '✓ Buildable' : b.is_buildable === false ? '✗ Non-buildable' : '? Unknown'}
                  </p>
                  <p className="text-sm text-gray-700 mt-1">{String(b.explanation || '')}</p>
                  <p className="text-xs text-gray-500 mt-2">Confidence: {Number(b.confidence || 0) * 100}%</p>
                </div>
                {Array.isArray(b.rules_applied) && b.rules_applied.length > 0 && (
                  <div>
                    <p className="text-xs font-medium text-gray-500 mb-1">Rules applied:</p>
                    {(b.rules_applied as string[]).map((rule, i) => (
                      <p key={i} className="text-xs text-gray-600 pl-2 border-l-2 border-gray-200 mb-1">{rule}</p>
                    ))}
                  </div>
                )}
              </Section>
            ) : null;
          })()}

          {/* Data gaps */}
          {(() => {
            const gaps = (rj.data_gaps as string[]) || [];
            return gaps.length > 0 ? (
              <Section title="⚠ Data Gaps">
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <p className="text-sm text-yellow-800 font-medium mb-2">
                    The following data is missing and may affect report completeness:
                  </p>
                  <ul className="list-disc list-inside space-y-1">
                    {gaps.map((gap, i) => (
                      <li key={i} className="text-sm text-yellow-700 font-mono">{gap}</li>
                    ))}
                  </ul>
                </div>
              </Section>
            ) : null;
          })()}

          {/* Actions */}
          <div className="flex gap-3 mt-6 pt-4 border-t">
            <a
              href={`/api/v1/reports/${reportId}/json`}
              target="_blank"
              className="bg-gray-800 text-white px-5 py-2 rounded-lg text-sm hover:bg-gray-900 transition-colors"
            >
              ↓ Download JSON
            </a>
            {summary.status === 'COMPLETED' ? (
              <a
                href={getReportPdfUrl(reportId)}
                target="_blank"
                className="bg-red-600 text-white px-5 py-2 rounded-lg text-sm hover:bg-red-700 transition-colors"
              >
                ↓ Download PDF
              </a>
            ) : (
              <span className="px-5 py-2 rounded-lg text-sm bg-gray-100 text-gray-400 cursor-not-allowed">
                PDF – available after completion
              </span>
            )}
          </div>
        </>
      )}
    </div>
  );
}
