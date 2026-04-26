'use client';

import { useParams } from 'next/navigation';
import Link from 'next/link';
import ReportDetail from '@/components/ReportDetail';

export default function ReportPage() {
  const params = useParams();
  const reportId = params?.id as string;

  if (!reportId) {
    return (
      <main className="min-h-screen bg-gray-50 flex items-center justify-center">
        <p className="text-gray-500">Report ID not found in URL.</p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-gray-100">
      <div className="max-w-3xl mx-auto px-4 py-8">
        <div className="mb-6">
          <Link href="/" className="text-blue-600 hover:text-blue-800 text-sm">
            ← Back to Search
          </Link>
        </div>
        <ReportDetail reportId={reportId} />
      </div>
    </main>
  );
}
