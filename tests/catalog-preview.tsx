import { renderToStaticMarkup } from 'react-dom/server'
import { CatalogDetail, CatalogList, findCatalogPreviewProduct } from '../src/components/catalog-preview/catalog'
import { createRelease, createSyntheticProduct, resolveFixtureLaunch } from './domain-fixtures'

const authorial = createSyntheticProduct(2)
const pure = createSyntheticProduct()
const pureId = `${pure.id}-pure`
const context = resolveFixtureLaunch(createRelease('PREVIEW', 0, {
  products: [
    { ...authorial, variants: authorial.variants.map((variant, index) => ({
      ...variant, nominalVolumeMl: index === 0 ? 300 : 500,
    })) },
    {
      ...pure,
      id: pureId,
      slug: `${pure.slug}-puro`,
      category: 'PURE',
      name: `${pure.name} — Puro`,
      variants: pure.variants.map((variant) => ({
        ...variant, productId: pureId, sku: `${variant.sku}-pure`,
      })),
    },
  ],
}))

export function renderCatalogPreview(url: URL) {
  if (context.state !== 'PREVIEW') throw new Error('Configuração sintética inválida')
  const list = url.pathname === '/cardapio'
  const match = /^\/cardapio\/([a-z0-9-]+)$/u.exec(url.pathname)
  const product = match ? findCatalogPreviewProduct(context.products, match[1]) : undefined
  const status = list || product ? 200 : 404
  const markup = renderToStaticMarkup(
    <html lang="pt-BR">
      {/* eslint-disable-next-line @next/next/no-head-element -- Documento servido pelo harness Vite, fora do Next. */}
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="robots" content="noindex, nofollow" />
        <title>{product ? `${product.name} | GOODZ Preview` : list ? 'Cardápio | GOODZ Preview' : 'Página não encontrada | GOODZ Preview'}</title>
        {/* eslint-disable-next-line @next/next/no-css-tags -- Folha local do harness Vite. */}
        <link rel="stylesheet" href="/tests/catalog-preview.css" />
      </head>
      <body>
        <a className="skip" href="#conteudo">Pular para o conteúdo</a>
        <header><a href="/cardapio">GOODZ AÇAÍ</a><span>Preview local · dados de teste</span></header>
        <main id="conteudo" tabIndex={-1}>
          {product ? <CatalogDetail product={product} sku={url.searchParams.get('volume') ?? undefined} />
            : list ? <CatalogList products={context.products} category={url.searchParams.get('categoria')} />
              : <><h1>Página não encontrada</h1><a href="/cardapio">Voltar ao cardápio</a></>}
        </main>
      </body>
    </html>,
  )
  return { status, html: `<!doctype html>${markup}` }
}
