import Image from 'next/image'
import { SiteShell } from '../components/site-shell'

const visualStudies = [
  {
    src: '/brand/goodz-visual-one.webp',
    alt: 'Estudo conceitual GOODZ com um copo ilustrativo em tons de roxo e creme.',
  },
  {
    src: '/brand/goodz-visual-two.webp',
    alt: 'Estudo conceitual GOODZ com um copo ilustrativo em tons de roxo e creme.',
  },
  {
    src: '/brand/goodz-visual-three.webp',
    alt: 'Estudo conceitual GOODZ com um copo ilustrativo em tons de roxo e creme.',
  },
] as const

const referenceCategories = [
  'Açaís',
  'Copos especiais',
  'Adicionais',
  'Bebidas',
  'Combos',
] as const

const launchSteps = [
  {
    number: '1',
    title: 'Conheça',
    description: 'O conteúdo do cardápio será apresentado após validação.',
  },
  {
    number: '2',
    title: 'Escolha',
    description: 'Composições, volumes e disponibilidade ainda não foram publicados.',
  },
  {
    number: '3',
    title: 'Acompanhe',
    description: 'Os canais oficiais serão divulgados quando estiverem ativos.',
  },
] as const

export default function HomePage() {
  return (
    <SiteShell>
      <main className="site-main mx-auto max-w-[1360px] px-3 pb-8 sm:px-6 lg:px-8" id="main-content" tabIndex={-1}>
        <section aria-labelledby="hero-title" className="urban-hero text-cream" id="inicio">
          <Image
            alt="Arte conceitual GOODZ em cenário urbano com copos ilustrativos de açaí."
            className="urban-hero__image"
            height={810}
            loading="eager"
            src="/brand/goodz-urban-hero.webp"
            unoptimized
            width={1440}
          />
          <div className="urban-hero__content mx-auto flex w-full max-w-7xl flex-col items-start px-5 py-12 sm:px-8 sm:py-16">
            <p className="urban-hero__eyebrow mb-5 font-bold uppercase tracking-[0.2em] text-lime">
              GOODZ Urban
            </p>
            <h1 className="urban-hero__title m-0 max-w-full font-black italic" id="hero-title">
              <span className="block">Bateu vontade?</span>{' '}
              <span className="block">Vai de <span className="text-lime">GOODZ.</span></span>
            </h1>
            <p className="urban-hero__notice mt-6 max-w-md text-base leading-relaxed sm:text-lg">
              A identidade GOODZ em construção. As informações comerciais ainda não estão disponíveis.
            </p>
            <a className="urban-hero__link mt-7 inline-flex min-h-12 items-center gap-4 rounded-full bg-lime px-6 py-3 font-bold text-deep-plum no-underline" href="#destaques">
              Explorar a identidade
              <span aria-hidden="true" className="text-xl leading-none">→</span>
            </a>
            <p className="urban-hero__caption mt-5 text-xs font-semibold uppercase tracking-widest text-cream/80">
              Arte conceitual · pré-lançamento
            </p>
          </div>
          <span aria-hidden="true" className="urban-hero__accent" />
        </section>

        <section
          aria-labelledby="highlights-title"
          className="visual-showcase mt-5 grid grid-cols-3 gap-2 rounded-3xl bg-cream p-3 text-deep-plum sm:gap-5 sm:p-6 lg:grid-cols-[minmax(11rem,0.8fr)_repeat(3,minmax(0,1fr))] lg:items-center lg:gap-4 lg:p-7"
          id="destaques"
        >
          <div className="visual-showcase__intro col-span-3 flex flex-col justify-center px-1 py-2 sm:px-3 lg:col-span-1 lg:px-1">
            <p className="m-0 text-xs font-black uppercase tracking-[0.16em] text-berry">GOODZ Urban</p>
            <h2 className="m-0 mt-2 text-3xl font-black italic leading-none sm:text-4xl" id="highlights-title">
              Destaques visuais
            </h2>
            <p className="m-0 mt-4 text-sm leading-relaxed sm:text-base">
              Estudos conceituais. Não representam produtos ou ofertas disponíveis.
            </p>
          </div>
          {visualStudies.map((study, index) => (
            <article className="visual-card overflow-hidden rounded-2xl bg-cream p-2 lg:flex lg:items-center lg:gap-3" key={study.src}>
              <div className="visual-card__image-wrap overflow-hidden rounded-xl bg-berry lg:size-32 lg:shrink-0">
                <Image
                  alt={study.alt}
                  className="visual-card__image block h-full w-full object-cover"
                  height={510}
                  loading="lazy"
                  src={study.src}
                  unoptimized
                  width={510}
                />
              </div>
              <div className="px-1 py-2 text-center sm:px-2 sm:py-3 lg:text-left">
                <h3 className="m-0 text-[0.65rem] font-black sm:text-sm lg:text-base">Estudo {index + 1}</h3>
              </div>
            </article>
          ))}
        </section>

        <section aria-labelledby="categories-title" className="category-reference py-9 sm:py-12" id="categorias">
          <div className="category-reference__heading mb-5 flex flex-col gap-2 sm:mb-7 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="m-0 text-xs font-black uppercase tracking-[0.16em] text-lime">Referência visual</p>
              <h2 className="m-0 mt-2 text-3xl font-black italic text-cream sm:text-4xl" id="categories-title">
                Categorias em preparação
              </h2>
            </div>
            <p className="m-0 max-w-lg text-sm leading-relaxed text-cream/85 sm:text-base">
              Rótulos da referência, sem navegação ou conteúdo comercial publicado.
            </p>
          </div>
          <ul className="category-list m-0 grid list-none grid-cols-2 gap-3 p-0 sm:grid-cols-3 lg:grid-cols-5">
            {referenceCategories.map((category, index) => (
              <li className={`category-tile${index === 0 ? ' category-tile--featured' : ''}`} key={category}>
                <span aria-hidden="true" className="category-tile__symbol">{['◉', '▣', '+', '◌', '◇'][index]}</span>
                <span>{category}</span>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="about-title" className="about-panel grid overflow-hidden rounded-3xl bg-cream text-deep-plum md:grid-cols-[minmax(0,1.1fr)_minmax(0,1.5fr)]" id="sobre-goodz">
          <div className="about-panel__image-wrap min-h-64 overflow-hidden bg-berry md:min-h-[23rem]">
            <Image
              alt="Arte mural conceitual com a identidade visual GOODZ."
              className="about-panel__image block h-full w-full object-cover"
              height={600}
              loading="lazy"
              src="/brand/goodz-urban-wall.webp"
              unoptimized
              width={1200}
            />
          </div>
          <div className="about-panel__content flex flex-col justify-center p-6 sm:p-9 lg:p-12">
            <p className="m-0 text-xs font-black uppercase tracking-[0.16em] text-berry">GOODZ AÇAÍ</p>
            <h2 className="m-0 mt-3 text-3xl font-black italic sm:text-4xl" id="about-title">
              Uma identidade urbana.
            </h2>
            <p className="m-0 mt-5 max-w-xl text-base leading-relaxed sm:text-lg">
              Esta apresentação visual reúne estudos da marca GOODZ Urban. O conteúdo institucional definitivo será publicado após validação.
            </p>
            <ul className="about-panel__points mt-6 grid list-none gap-3 p-0 sm:grid-cols-3">
              <li><span aria-hidden="true" className="about-panel__point-mark">◈</span><span>Identidade visual</span></li>
              <li><span aria-hidden="true" className="about-panel__point-mark">↗</span><span>Arte conceitual</span></li>
              <li><span aria-hidden="true" className="about-panel__point-mark">✳</span><span>Pré-lançamento</span></li>
            </ul>
          </div>
        </section>

        <section aria-labelledby="steps-title" className="order-preview py-10 sm:py-14" id="como-pedir">
          <div className="order-preview__heading mb-6 grid gap-4 sm:mb-8 sm:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)] sm:items-end">
            <div>
              <p className="m-0 text-xs font-black uppercase tracking-[0.16em] text-lime">Quando estiver disponível</p>
              <h2 className="m-0 mt-2 text-3xl font-black italic text-cream sm:text-4xl" id="steps-title">
                Como pedir
              </h2>
            </div>
            <p className="m-0 max-w-2xl text-sm leading-relaxed text-cream/85 sm:text-base">
              Etapas ilustrativas. Nenhum pedido ou canal de compra está ativo neste pré-lançamento.
            </p>
          </div>
          <div className="order-preview__steps grid gap-3 md:grid-cols-3 md:gap-5">
            {launchSteps.map((step) => (
              <article className="order-step flex items-start gap-4 rounded-2xl border border-cream/35 p-4 text-cream sm:p-5" key={step.number}>
                <span aria-hidden="true" className="order-step__number inline-flex size-11 shrink-0 items-center justify-center rounded-full bg-lime text-xl font-black text-deep-plum">{step.number}</span>
                <div>
                  <h3 className="m-0 text-lg font-black sm:text-xl">{step.title}</h3>
                  <p className="m-0 mt-2 text-sm leading-relaxed text-cream/85">{step.description}</p>
                </div>
              </article>
            ))}
          </div>
        </section>

      </main>
    </SiteShell>
  )
}
