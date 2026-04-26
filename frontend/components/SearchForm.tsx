'use client';

import { useState } from 'react';
import { searchAddresses, searchParcels, createReport, SearchResult } from '@/lib/api';

interface SearchFormProps {
  onReportCreated: (reportId: string) => void;
}

export default function SearchForm({ onReportCreated }: SearchFormProps) {
  const [query, setQuery] = useState('');
  const [searchType, setSearchType] = useState<'address' | 'parcel'>('address');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);

  async function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setResults([]);
    try {
      const data = searchType === 'address'
        ? await searchAddresses(query)
        : await searchParcels(query);
      setResults(data);
      if (data.length === 0) setError('No results found.');
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Search failed');
    } finally {
      setLoading(false);
    }
  }

  async function handleCreateReport(result: SearchResult) {
    setCreating(true);
    setError(null);
    try {
      const params = searchType === 'address'
        ? { input_address: result.full_address }
        : {
            input_parcel_number: result.parcel_number,
            input_cadastral_area: result.cadastral_area_name ?? undefined,
          };
      const report = await createReport(params);
      onReportCreated(report.id);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Report creation failed');
    } finally {
      setCreating(false);
    }
  }

  async function handleDirectReport(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setCreating(true);
    setError(null);
    try {
      const params = searchType === 'address'
        ? { input_address: query }
        : { input_parcel_number: query };
      const report = await createReport(params);
      onReportCreated(report.id);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Report creation failed');
    } finally {
      setCreating(false);
    }
  }

  return (
    <div className="bg-white rounded-xl shadow p-6 max-w-2xl mx-auto">
      <h2 className="text-xl font-semibold text-gray-800 mb-4">Search Property</h2>

      <div className="flex gap-3 mb-4">
        <button
          onClick={() => setSearchType('address')}
          className={`px-4 py-2 rounded-lg font-medium transition-colors ${
            searchType === 'address'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          By Address
        </button>
        <button
          onClick={() => setSearchType('parcel')}
          className={`px-4 py-2 rounded-lg font-medium transition-colors ${
            searchType === 'parcel'
              ? 'bg-blue-600 text-white'
              : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
          }`}
        >
          By Parcel Number
        </button>
      </div>

      <form onSubmit={handleSearch} className="flex gap-2 mb-4">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={searchType === 'address' ? 'e.g. Václavské náměstí 1, Praha' : 'e.g. 1234/5'}
          className="flex-1 border border-gray-300 rounded-lg px-4 py-2 text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          disabled={loading}
          className="bg-blue-600 text-white px-5 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 transition-colors"
        >
          {loading ? 'Searching…' : 'Search'}
        </button>
        <button
          type="button"
          onClick={handleDirectReport}
          disabled={creating || !query.trim()}
          className="bg-green-600 text-white px-5 py-2 rounded-lg hover:bg-green-700 disabled:opacity-50 transition-colors"
          title="Create report directly without searching"
        >
          {creating ? 'Creating…' : 'Create Report'}
        </button>
      </form>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 rounded-lg px-4 py-3 mb-4">
          {error}
        </div>
      )}

      {results.length > 0 && (
        <div className="space-y-2">
          <p className="text-sm text-gray-500">{results.length} result(s) found:</p>
          {results.map((result) => (
            <div
              key={result.id}
              className="border border-gray-200 rounded-lg p-3 flex items-center justify-between hover:bg-gray-50"
            >
              <div>
                <p className="font-medium text-gray-800">
                  {result.full_address || result.parcel_number || result.id}
                </p>
                {result.cadastral_area_name && (
                  <p className="text-sm text-gray-500">
                    Cadastral area: {result.cadastral_area_name}
                    {result.land_use ? ` · ${result.land_use}` : ''}
                    {result.area_m2 ? ` · ${result.area_m2} m²` : ''}
                  </p>
                )}
              </div>
              <button
                onClick={() => handleCreateReport(result)}
                disabled={creating}
                className="ml-4 bg-green-600 text-white px-4 py-1.5 rounded-lg text-sm hover:bg-green-700 disabled:opacity-50 transition-colors"
              >
                {creating ? '…' : 'Report'}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
