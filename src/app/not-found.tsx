import Link from 'next/link'
import { SiteShell } from '../components/site-shell'

export default function NotFound() {
  return (
    <SiteShell minimalNavigation>
      <main className="bg-berry text-cream" id="main-content" tabIndex={-1}>
        <section className="mx-auto flex min-h-[30rem] max-w-7xl flex-col items-start justify-center gap-6 px-4 py-16 sm:min-h-[36rem] sm:px-6 sm:py-24">
          <p className="m-0 text-sm font-bold uppercase tracking-[0.16em] text-lime">
            GOODZ AÇAÍ
          </p>
          <p
            aria-hidden="true"
            className="m-0 text-8xl font-black italic leading-none tracking-tighter text-lime sm:text-9xl"
          >
            404
          </p>
          <h1 className="m-0 text-4xl font-bold tracking-tight sm:text-6xl">
            Página não encontrada
          </h1>
          <p className="m-0 max-w-xl text-base leading-7 text-cream sm:text-lg">
            O caminho solicitado não faz parte deste site.
          </p>
          <Link
            className="inline-flex min-h-12 items-center rounded-lg bg-lime px-4 py-3 font-semibold text-deep-plum underline-offset-4"
            href="/"
          >
            Voltar ao início
          </Link>
        </section>
      </main>
    </SiteShell>
  )
}
