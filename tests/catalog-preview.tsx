import { renderToStaticMarkup } from 'react-dom/server'
import { CatalogDetail, CatalogList, findCatalogPreviewProduct } from '../src/components/catalog-preview/catalog'
import type { ProductCategory } from '../src/domain/contracts'
import { resolveContextualChannelAction } from '../src/domain/launch-policy'
import { createRelease, createSyntheticProduct, createTrustedAuthorizationSnapshot, resolveFixtureLaunch } from './domain-fixtures'
import { PreviewChannelSelection } from '../src/components/catalog-preview/channels'

const authorial = createSyntheticProduct(2)
const pure = createSyntheticProduct()
const pureId = `${pure.id}-pure`
const products = [
  { ...authorial, name: 'Açaí autoral (teste)', variants: authorial.variants.map((variant, index) => ({
    ...variant, nominalVolumeMl: index === 0 ? 300 : 500,
  })) },
  {
    ...pure,
    id: pureId,
    slug: `${pure.slug}-puro`,
    category: 'PURE',
    name: 'Açaí puro (teste)',
    description: `${pure.description} Variante de catálogo da categoria Puros.`,
    variants: pure.variants.map((variant) => ({
      ...variant, productId: pureId, sku: `${variant.sku}-pure`,
    })),
  },
]
const context = resolveFixtureLaunch(createRelease('PREVIEW', 0, { products }))

// The ACTIVE resolver is exercised only with synthetic data inside this harness.
// The preview release itself remains PREVIEW and exposes no real channel action.
const simulation = resolveFixtureLaunch(
  createRelease('ACTIVE', 0b111, { products }),
  createTrustedAuthorizationSnapshot({ approvedProducts: products }),
)

function renderSimulatedChannels(slug: string, sku: string, selectedId: string | null, returnCategory?: ProductCategory) {
  const resolved = resolveContextualChannelAction(simulation, slug, sku)
  const action = resolved.kind === 'ready' ? resolved.action : undefined
  const eligible = action?.kind === 'direct' ? [action.channel] : action?.channels ?? []
  const options = eligible.map(({ id, label }) => ({ id, label }))
  return <PreviewChannelSelection sku={sku} options={options} selectedId={selectedId} returnCategory={returnCategory} />
}

function readSelection(params: URLSearchParams, name: 'volume' | 'canal' | 'categoria'): string | null {
  const values = params.getAll(name)
  // An empty value follows the invalid-selection path, while null means absent.
  return values.length > 1 ? '' : values[0] ?? null
}

export function renderCatalogPreview(url: URL) {
  if (context.state !== 'PREVIEW') throw new Error('Configuração sintética inválida')
  const list = url.pathname === '/cardapio'
  const match = /^\/cardapio\/([a-z0-9-]+)$/u.exec(url.pathname)
  const product = match ? findCatalogPreviewProduct(context.products, match[1]) : undefined
  const category = readSelection(url.searchParams, 'categoria')
  const returnCategory = product && category === product.category ? product.category : undefined
  const selectedChannel = readSelection(url.searchParams, 'canal')
  const status = list || product ? 200 : 404
  const description = product?.description ?? (list
    ? 'Catálogo sintético para validar categorias e volumes no preview local GOODZ.'
    : 'O endereço solicitado não está disponível no preview local GOODZ.')
  const markup = renderToStaticMarkup(
    <html lang="pt-BR">
      {/* eslint-disable-next-line @next/next/no-head-element -- Documento servido pelo harness Vite, fora do Next. */}
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <meta name="robots" content="noindex, nofollow" />
        <meta name="description" content={description} />
        <title>{product ? `${product.name} | GOODZ Preview` : list ? 'Cardápio | GOODZ Preview' : 'Página não encontrada | GOODZ Preview'}</title>
        {/* eslint-disable-next-line @next/next/no-css-tags -- Folha local do harness Vite. */}
        <link rel="stylesheet" href="/tests/catalog-preview.css" />
      </head>
      <body>
        <a className="skip" href="#conteudo">Pular para o conteúdo</a>
        <header><a href="/cardapio">GOODZ AÇAÍ</a><span>Preview local · dados de teste</span></header>
        <main id="conteudo" tabIndex={-1}>
          {product ? <CatalogDetail
            product={product}
            sku={readSelection(url.searchParams, 'volume') ?? undefined}
            returnCategory={returnCategory}
            renderChannels={(sku) => renderSimulatedChannels(product.slug, sku, selectedChannel, returnCategory)}
          />
            : list ? <CatalogList products={context.products} category={category} />
              : <><h1>Página não encontrada</h1><a href="/cardapio">Voltar ao cardápio</a></>}
        </main>
      </body>
    </html>,
  )
  return { status, html: `<!doctype html>${markup}` }
}
