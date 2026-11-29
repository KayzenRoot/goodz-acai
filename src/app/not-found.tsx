import Link from 'next/link'

export default function NotFound() {
  return (
    <main className="min-h-screen bg-page px-6 py-12 text-ink sm:px-10">
      <section className="mx-auto flex min-h-[calc(100vh-6rem)] max-w-3xl flex-col justify-center gap-6 rounded-2xl border border-line bg-panel p-8 shadow-sm sm:p-12">
        <p className="text-sm font-semibold uppercase tracking-[0.14em] text-muted">
          Ambiente técnico
        </p>
        <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
          Página não encontrada
        </h1>
        <p className="max-w-xl text-base leading-7 text-muted">
          O caminho solicitado não faz parte deste ambiente de desenvolvimento.
        </p>
        <Link
          className="w-fit rounded-lg border border-line px-4 py-2 text-sm font-semibold text-ink underline underline-offset-4"
          href="/"
        >
          Voltar ao início
        </Link>
      </section>
    </main>
  )
}
