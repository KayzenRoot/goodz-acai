import { SiteShell } from '../components/site-shell'

export default function HomePage() {
  return (
    <SiteShell>
      <main className="bg-deep-plum" id="main-content" tabIndex={-1}>
        <section aria-labelledby="hero-title" className="urban-hero text-cream" id="inicio">
          <div className="mx-auto flex max-w-7xl flex-col items-start gap-8 px-5 sm:px-8">
            <h1 className="urban-hero__title m-0 max-w-full font-black italic" id="hero-title">
              <span className="block">Bateu vontade?</span>{' '}
              <span className="block">Vai de <span className="text-lime">GOODZ.</span></span>
            </h1>
            <a
              className="inline-flex min-h-12 max-w-full items-center rounded-full bg-lime px-6 py-3 text-base font-bold text-deep-plum hover:underline"
              href="#pre-lancamento"
            >
              Sobre o lançamento
            </a>
          </div>
        </section>
        <section
          aria-labelledby="launch-title"
          className="mx-auto max-w-7xl px-5 pb-12 sm:px-8 sm:pb-16"
          id="pre-lancamento"
        >
          <div className="grid items-center gap-4 rounded-3xl bg-cream px-6 py-9 text-deep-plum sm:px-10 sm:py-12 md:grid-cols-[minmax(0,2fr)_minmax(0,3fr)] md:gap-9">
            <h2 className="m-0 text-2xl font-black tracking-tight sm:text-4xl" id="launch-title">
              Pré-lançamento
            </h2>
            <p className="m-0 max-w-md text-base leading-relaxed sm:text-lg">
              Site em pré-lançamento. Informações comerciais ainda não estão disponíveis.
            </p>
          </div>
        </section>
      </main>
    </SiteShell>
  )
}
