import type { ReactNode } from 'react'
import { SiteFooter } from './site-footer'
import { SiteHeader } from './site-header'

type SiteShellProps = {
  children: ReactNode
  minimalNavigation?: boolean
}

export function SiteShell({ children, minimalNavigation = false }: SiteShellProps) {
  return (
    <>
      <a className="skip-link" href="#main-content">
        Pular para o conteúdo
      </a>
      <SiteHeader minimalNavigation={minimalNavigation} />
      {children}
      <SiteFooter minimalNavigation={minimalNavigation} />
    </>
  )
}
