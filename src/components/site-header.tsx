import Link from 'next/link'

type SiteHeaderProps = {
  minimalNavigation?: boolean
}

export function SiteHeader({ minimalNavigation = false }: SiteHeaderProps) {
  return (
    <header className="site-header border-b bg-deep-plum text-cream">
      <div className="site-header__inner mx-auto grid max-w-7xl grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-3 px-4 py-3 sm:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] sm:gap-x-8 sm:px-8 sm:py-5">
        <p className="m-0 text-base font-bold tracking-wide">
          {minimalNavigation ? (
            <Link className="text-cream underline-offset-4" href="/">
              GOODZ AÇAÍ
            </Link>
          ) : (
            <span>GOODZ AÇAÍ</span>
          )}
        </p>
        {!minimalNavigation && (
          <nav aria-label="Navegação institucional">
            <ul className="m-0 flex list-none flex-wrap gap-x-4 gap-y-3 p-0 text-sm font-semibold sm:gap-x-8">
              <li>
                <a className="inline-flex min-h-11 items-center text-cream underline decoration-lime decoration-2 underline-offset-8" href="#inicio">
                  Início
                </a>
              </li>
              <li>
                <a className="inline-flex min-h-11 items-center text-cream underline-offset-8 hover:underline" href="#pre-lancamento">
                  Pré-lançamento
                </a>
              </li>
            </ul>
          </nav>
        )}
      </div>
    </header>
  )
}
