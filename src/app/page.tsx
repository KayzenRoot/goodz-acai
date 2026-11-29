import { bootstrapStatus } from '../content/release'

export default function HomePage() {
  return (
    <main className="min-h-screen bg-page px-6 py-12 text-ink sm:px-10">
      <section className="mx-auto flex min-h-[calc(100vh-6rem)] max-w-3xl flex-col justify-center gap-6 rounded-2xl border border-line bg-panel p-8 shadow-sm sm:p-12">
        <p className="text-sm font-semibold uppercase tracking-[0.14em] text-muted">
          {bootstrapStatus.label}
        </p>
        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          GOODZ DIGITAL
        </h1>
        <p className="max-w-xl text-base leading-7 text-muted">
          Ambiente de desenvolvimento em construção. Esta página técnica não
          contém catálogo nem representa uma operação comercial.
        </p>
      </section>
    </main>
  )
}
