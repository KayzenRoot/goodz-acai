import Link from 'next/link'
import { SiteMobileNavigation } from './site-mobile-navigation'
import { SiteWordmark } from './site-wordmark'

type SiteHeaderProps = {
  minimalNavigation?: boolean
}

export function SiteHeader({ minimalNavigation = false }: SiteHeaderProps) {
  return (
    <header className="site-header border-b bg-deep-plum text-cream">
      <div className="site-header__inner mx-auto grid max-w-7xl grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 gap-y-3 px-4 py-3 md:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] md:gap-x-7 md:px-8 md:py-5">
        <p className="site-header__brand col-start-1 row-start-1 m-0 text-base font-black tracking-wide">
          {minimalNavigation ? (
            <Link className="inline-block text-cream underline-offset-4" href="/">
              <SiteWordmark />
            </Link>
          ) : (
            <SiteWordmark />
          )}
        </p>
        {!minimalNavigation && (
          <nav
            aria-label="Navegação institucional"
            className="col-start-2 row-start-1 hidden md:block md:justify-self-center"
          >
            <ul className="m-0 flex list-none flex-nowrap gap-x-4 p-0 text-sm font-semibold lg:gap-x-7">
              <li>
                <a className="inline-flex min-h-11 items-center whitespace-nowrap text-cream underline-offset-8 hover:underline" href="#inicio">
                  Início
                </a>
              </li>
              <li>
                <a className="inline-flex min-h-11 items-center whitespace-nowrap text-cream underline-offset-8 hover:underline" href="#categorias">
                  Cardápio
                </a>
              </li>
              <li>
                <a className="inline-flex min-h-11 items-center whitespace-nowrap text-cream underline-offset-8 hover:underline" href="#sobre-goodz">
                  Sobre a GOODZ
                </a>
              </li>
              <li>
                <a className="inline-flex min-h-11 items-center whitespace-nowrap text-cream underline-offset-8 hover:underline" href="#como-pedir">
                  Como pedir
                </a>
              </li>
            </ul>
          </nav>
        )}
        {!minimalNavigation && (
          <span className="site-header__status col-start-3 row-start-1 hidden justify-self-end rounded-full border border-lime px-4 py-2 text-xs font-bold uppercase tracking-wider text-lime md:inline-flex md:items-center">
            Pré-lançamento
          </span>
        )}
        {!minimalNavigation && <SiteMobileNavigation />}
      </div>
    </header>
  )
}
