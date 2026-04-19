import type { Metadata } from 'next'
import { Geist, Geist_Mono } from 'next/font/google'
import './globals.css'

const geistSans = Geist({
  subsets: ['latin'],
  variable: '--font-geist-sans',
})

const geistMono = Geist_Mono({
  subsets: ['latin'],
  variable: '--font-geist-mono',
})

export const metadata: Metadata = {
  title: 'Reddit Archive - Self-Hosted Reddit Data Browser',
  description: 'Premium self-hosted Reddit archive with advanced search, filtering, and offline capabilities.',
  keywords: 'reddit, archive, search, data, self-hosted, offline, dashboard',
  authors: [{ name: 'Reddit Archive Team' }],
  robots: 'index, follow',
  openGraph: {
    type: 'website',
    title: 'Reddit Archive - Self-Hosted Reddit Data Browser',
    description: 'Premium self-hosted Reddit archive with advanced search, filtering, and offline capabilities.',
    images: ['/og-image.png'],
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Reddit Archive - Self-Hosted Reddit Data Browser',
    description: 'Premium self-hosted Reddit archive with advanced search, filtering, and offline capabilities.',
    images: ['/og-image.png'],
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={`${geistSans.variable} ${geistMono.variable} font-sans antialiased`}>
        <div className="min-h-[100dvh] w-full">
          {children}
        </div>
      </body>
    </html>
  )
}