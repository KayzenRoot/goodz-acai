type SiteFooterProps = {
  minimalNavigation?: boolean
}

export function SiteFooter({ minimalNavigation = false }: SiteFooterProps) {
  return (
    <footer className="site-footer border-t bg-deep-plum text-cream">
      <div className="mx-auto grid max-w-7xl grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-4 px-4 py-6 sm:grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] sm:gap-x-8 sm:px-8">
        <p className="m-0 text-sm font-bold tracking-wide">GOODZ AÇAÍ</p>
        {!minimalNavigation && (
          <nav aria-label="Navegação do rodapé" className="justify-self-end sm:justify-self-center">
            <ul className="m-0 flex list-none flex-wrap gap-x-4 gap-y-2 p-0 text-sm font-semibold">
              <li>
                <a className="inline-flex min-h-11 items-center text-cream underline-offset-8 hover:underline" href="#inicio">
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
        <p className="col-span-2 row-start-2 m-0 text-sm sm:col-span-1 sm:col-start-3 sm:row-start-1 sm:justify-self-end">
          Bateu vontade? Vai de GOODZ.
        </p>
      </div>
    </footer>
  )
}
