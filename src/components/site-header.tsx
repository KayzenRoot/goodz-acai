import Link from 'next/link'

type SiteHeaderProps = {
  minimalNavigation?: boolean
}

export function SiteHeader({ minimalNavigation = false }: SiteHeaderProps) {
  return (
    <header className="site-header border-b bg-deep-plum text-cream">
      <div className="site-header__inner mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-x-8 gap-y-3 px-5 py-5 sm:px-8">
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
            <ul className="m-0 flex list-none flex-wrap gap-x-5 gap-y-3 p-0 text-sm font-semibold sm:gap-x-8">
              <li>
                <a className="text-cream underline decoration-lime decoration-2 underline-offset-8" href="#inicio">
                  Início
                </a>
              </li>
              <li>
                <a className="text-cream underline-offset-8 hover:underline" href="#pre-lancamento">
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
