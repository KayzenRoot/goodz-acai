import { bootstrapStatus } from '../content/release'
import { SiteShell } from '../components/site-shell'

export default function HomePage() {
  return (
    <SiteShell>
      <main id="main-content" tabIndex={-1}>
        <section
          aria-labelledby="hero-title"
          className="bg-berry text-cream"
          id="inicio"
        >
          <div className="mx-auto flex min-h-[30rem] max-w-7xl flex-col justify-center gap-6 px-4 py-16 sm:min-h-[36rem] sm:px-6 sm:py-24 lg:min-h-[42rem]">
            <p className="m-0 text-sm font-bold uppercase tracking-[0.16em] text-lime">
              GOODZ AÇAÍ
            </p>
            <h1
              className="m-0 max-w-5xl text-5xl font-black leading-[0.98] tracking-tight text-cream sm:text-7xl lg:text-8xl"
              id="hero-title"
            >
              Bateu vontade?{' '}
              <span className="text-lime">Vai de GOODZ.</span>
            </h1>
          </div>
        </section>
        <section
          aria-labelledby="launch-title"
          className="bg-cream text-deep-plum"
          id="pre-lancamento"
        >
          <div className="mx-auto max-w-7xl px-4 py-16 sm:px-6 sm:py-24">
            <p className="m-0 text-sm font-bold uppercase tracking-[0.16em]">
              {bootstrapStatus.state}
            </p>
            <h2
              className="mb-4 mt-3 text-3xl font-bold tracking-tight sm:text-4xl"
              id="launch-title"
            >
              Pré-lançamento
            </h2>
            <p className="m-0 max-w-2xl text-base leading-7 sm:text-lg">
              Site em pré-lançamento. Informações comerciais ainda não estão disponíveis.
            </p>
          </div>
        </section>
      </main>
    </SiteShell>
  )
}
