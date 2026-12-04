import { SiteWordmark } from './site-wordmark'

type SiteFooterProps = {
  minimalNavigation?: boolean
}

const footerLinks = [
  { href: '#inicio', label: 'Início' },
  { href: '#destaques', label: 'Destaques visuais' },
  { href: '#sobre-goodz', label: 'Sobre a GOODZ' },
] as const

export function SiteFooter({ minimalNavigation = false }: SiteFooterProps) {
  return (
    <footer className="site-footer border-t bg-deep-plum text-cream">
      <div className="mx-auto grid max-w-7xl grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-4 px-4 py-6 sm:px-8 lg:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] lg:gap-x-8">
        <div className="contents md:col-span-2 md:flex md:items-center md:justify-center md:gap-6 lg:col-span-1 lg:justify-start">
          <p className="m-0 shrink-0 text-sm font-black tracking-wide"><SiteWordmark /></p>
          <p className="col-span-2 row-start-3 m-0 text-sm font-bold md:border-s md:border-cream/25 md:ps-3 lg:ps-6">
            Bateu vontade? Vai de GOODZ.
          </p>
        </div>
        {!minimalNavigation && (
          <nav aria-label="Navegação do rodapé" className="col-span-2 row-start-2 md:justify-self-center lg:col-span-1 lg:col-start-2 lg:row-start-1">
            <ul className="m-0 flex list-none flex-wrap gap-x-4 gap-y-1 p-0 text-sm font-semibold">
              {footerLinks.map((link) => (
                <li key={link.href}>
                  <a className="inline-flex min-h-11 items-center text-cream underline-offset-8 hover:underline" href={link.href}>
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        )}
      </div>
    </footer>
  )
}
