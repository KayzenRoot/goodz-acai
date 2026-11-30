import Link from 'next/link'

type SiteHeaderProps = {
  minimalNavigation?: boolean
}

export function SiteHeader({ minimalNavigation = false }: SiteHeaderProps) {
  return (
    <header className="site-header bg-berry text-cream">
      <div className="site-header__inner mx-auto flex max-w-7xl flex-col gap-4 px-4 py-4 sm:px-6 md:flex-row md:items-center md:justify-between md:gap-8">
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
            <ul className="m-0 flex list-none flex-wrap gap-x-5 gap-y-2 p-0 text-sm font-semibold sm:gap-x-7">
              <li>
                <a className="text-cream underline-offset-4" href="#inicio">
                  Início
                </a>
              </li>
              <li>
                <a className="text-cream underline-offset-4" href="#pre-lancamento">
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
