import type { Metadata } from 'next'
import type { ReactNode } from 'react'
import { siteMetadata } from './site-metadata'
import './globals.css'

export const metadata: Metadata = {
  title: siteMetadata.title,
  description: siteMetadata.description,
  robots: {
    index: false,
    follow: false,
  },
}

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode
}>) {
  return (
    <html lang="pt-BR">
      <body>{children}</body>
    </html>
  )
}
