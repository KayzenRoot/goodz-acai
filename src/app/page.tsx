import Image from 'next/image'
import { SiteShell } from '../components/site-shell'

const visualStudies = [
  {
    src: '/brand/goodz-visual-one.webp',
    alt: 'Copo ilustrativo GOODZ com camadas claras e roxas e cobertura dourada.',
  },
  {
    src: '/brand/goodz-visual-two.webp',
    alt: 'Copo ilustrativo GOODZ com camadas claras e roxas e cobertura escura.',
  },
  {
    src: '/brand/goodz-visual-three.webp',
    alt: 'Copo ilustrativo GOODZ com frutas em tons de amarelo e vermelho no topo.',
  },
] as const

export default function HomePage() {
  return (
    <SiteShell>
      <main className="site-main urban-home mx-auto max-w-[1400px] px-3 pb-6 sm:px-6 lg:px-8" id="main-content" tabIndex={-1}>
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
            <h1 className="urban-hero__title m-0 max-w-full font-black italic" id="hero-title">
              <span className="block">Bateu vontade?</span>{' '}
              <span className="block">Vai de <span className="text-lime">GOODZ.</span></span>
            </h1>
            <p className="urban-hero__notice mt-6 max-w-md text-base leading-relaxed sm:text-lg">
              A identidade GOODZ em construção. As informações comerciais ainda não estão disponíveis.
            </p>
            <p className="urban-hero__caption mt-5 text-xs font-semibold uppercase tracking-widest text-cream/80">
              Arte conceitual · pré-lançamento
            </p>
          </div>
        </section>

        <section
          aria-labelledby="highlights-title"
          className="visual-showcase grid grid-cols-3 gap-2 rounded-3xl bg-cream p-3 text-deep-plum sm:gap-4 sm:p-4 lg:grid-cols-[minmax(11rem,0.72fr)_repeat(3,minmax(0,1fr))] lg:items-center"
          id="destaques"
        >
          <div className="visual-showcase__intro col-span-3 flex flex-col justify-center px-1 py-2 sm:px-3 lg:col-span-1 lg:px-1">
            <h2 className="m-0 mt-2 text-3xl font-black italic leading-none sm:text-4xl" id="highlights-title">
              Destaques visuais
            </h2>
            <p className="m-0 mt-2 text-sm leading-relaxed sm:mt-4 sm:text-base">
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
              <div className="px-1 pt-1.5 pb-1 text-center sm:px-2 sm:py-3 lg:text-left">
                <h3 className="m-0 text-xs font-black sm:text-sm lg:text-base">Estudo {index + 1}</h3>
              </div>
            </article>
          ))}
        </section>

        <section aria-labelledby="about-title" className="about-panel mt-4 grid rounded-3xl bg-cream text-deep-plum sm:mt-5" id="sobre-goodz">
          <div className="about-panel__image-wrap overflow-hidden rounded-2xl bg-berry">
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
          <div className="about-panel__content">
            <h2 className="m-0 text-xl font-black leading-tight sm:text-3xl" id="about-title">
              A GOODZ AÇAÍ
            </h2>
            <p className="m-0 mt-2 text-sm leading-relaxed sm:text-base">
              Este painel reúne estudos visuais conceituais do pré-lançamento GOODZ.
            </p>
          </div>
          <ul className="about-panel__points m-0 grid list-none grid-cols-3 p-0">
            <li><span aria-hidden="true" className="about-panel__point-mark">◈</span><span>Identidade visual</span></li>
            <li><span aria-hidden="true" className="about-panel__point-mark">↗</span><span>Arte conceitual</span></li>
            <li><span aria-hidden="true" className="about-panel__point-mark">✳</span><span>Pré-lançamento</span></li>
          </ul>
        </section>

      </main>
    </SiteShell>
  )
}
