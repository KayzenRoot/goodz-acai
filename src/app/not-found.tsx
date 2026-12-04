import Link from 'next/link'
import { SiteShell } from '../components/site-shell'

export default function NotFound() {
  return (
    <SiteShell minimalNavigation>
      <main className="site-main mx-auto max-w-[1360px] px-3 py-5 sm:px-6 lg:px-8" id="main-content" tabIndex={-1}>
        <section aria-labelledby="not-found-title" className="urban-error rounded-3xl text-cream">
          <h1 className="m-0 font-black tracking-tight" id="not-found-title">
            <span className="urban-error__code block italic leading-none text-lime">
              404
            </span>
            <span className="mt-4 block text-3xl leading-tight sm:text-5xl">
              Página não encontrada
            </span>
          </h1>
          <p className="m-0 max-w-lg text-base leading-relaxed text-cream sm:text-lg">
            Confira o endereço ou volte à página inicial.
          </p>
          <Link
            className="inline-flex min-h-12 items-center gap-3 rounded-full bg-lime px-6 py-3 font-bold text-deep-plum no-underline hover:bg-cream"
            href="/"
          >
            Voltar ao início
            <span aria-hidden="true">→</span>
          </Link>
        </section>
      </main>
    </SiteShell>
  )
}
