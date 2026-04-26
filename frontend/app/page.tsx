'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import SearchForm from '@/components/SearchForm';

export default function HomePage() {
  const router = useRouter();
  const [recentReports, setRecentReports] = useState<string[]>([]);

  function handleReportCreated(reportId: string) {
    setRecentReports((prev) => [reportId, ...prev.slice(0, 4)]);
    router.push(`/reports/${reportId}`);
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-gray-100">
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="text-center mb-10">
          <h1 className="text-4xl font-bold text-gray-900 mb-3">
            🏠 Czech RE Due-Diligence
          </h1>
          <p className="text-lg text-gray-600">
            Property due-diligence reports for Czech Republic (ČR)
          </p>
        </div>

        <SearchForm onReportCreated={handleReportCreated} />

        {recentReports.length > 0 && (
          <div className="mt-8 bg-white rounded-xl shadow p-5 max-w-2xl mx-auto">
            <h3 className="font-medium text-gray-700 mb-3">Recent Reports</h3>
            <div className="space-y-2">
              {recentReports.map((id) => (
                <a
                  key={id}
                  href={`/reports/${id}`}
                  className="block text-blue-600 hover:text-blue-800 font-mono text-sm hover:underline"
                >
                  {id}
                </a>
              ))}
            </div>
          </div>
        )}

        <div className="mt-10 bg-white rounded-xl shadow p-5 max-w-2xl mx-auto">
          <h3 className="font-medium text-gray-700 mb-3">Getting Started</h3>
          <ol className="list-decimal list-inside space-y-2 text-sm text-gray-600">
            <li>Import cadastral data via the API (<code className="bg-gray-100 px-1 rounded">POST /api/v1/sources/register</code>)</li>
            <li>Import zoning / planning data</li>
            <li>Search for a property by address or parcel number</li>
            <li>Create a due-diligence report and download JSON or PDF</li>
          </ol>
          <p className="mt-3 text-xs text-gray-400">
            API documentation: <a href="http://localhost:8000/docs" className="text-blue-500 hover:underline" target="_blank">http://localhost:8000/docs</a>
          </p>
        </div>
      </div>
    </main>
  );
}
