import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'Czech RE Due-Diligence',
  description: 'Property due-diligence reports for Czech Republic',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="cs">
      <body className="bg-gray-50 min-h-screen">{children}</body>
    </html>
  );
}
