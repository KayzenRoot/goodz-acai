import { SiteWordmark } from './site-wordmark'

type SiteFooterProps = {
  minimalNavigation?: boolean
}

const footerLinks = [
  { href: '#inicio', label: 'Início' },
  { href: '#categorias', label: 'Cardápio' },
  { href: '#sobre-goodz', label: 'Sobre a GOODZ' },
  { href: '#como-pedir', label: 'Como pedir' },
] as const

export function SiteFooter({ minimalNavigation = false }: SiteFooterProps) {
  return (
    <footer className="site-footer border-t bg-deep-plum text-cream">
      <div className="mx-auto grid max-w-7xl grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-4 px-4 py-7 sm:px-8 md:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] md:gap-x-8 md:py-9">
        <p className="m-0 text-sm font-black tracking-wide"><SiteWordmark /></p>
        {!minimalNavigation && (
          <nav aria-label="Navegação do rodapé" className="col-span-2 md:col-span-1">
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
        <p className="col-span-2 row-start-3 m-0 text-sm md:col-span-1 md:col-start-3 md:row-start-1 md:justify-self-end">
          Bateu vontade? Vai de GOODZ.
        </p>
      </div>
    </footer>
  )
}
