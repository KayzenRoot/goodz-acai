import type { ReactNode } from 'react'
import type { ProductCategory } from '../../domain/contracts'
import {
  findProjectedProductBySlug,
  resolveVariantSelection,
  type ConfirmationProjection,
  type PublicProductProjection,
} from '../../domain/catalog'

const categoryNames: Record<ProductCategory, string> = {
  AUTHORIAL: 'Autorais',
  PURE: 'Puros',
  MY_WAY: 'My Way',
  TOGETHER: 'Together',
}

function catalogHref({ slug, category }: { slug?: string; category?: ProductCategory }): string {
  const pathname = slug ? `/cardapio/${encodeURIComponent(slug)}` : '/cardapio'
  return category ? `${pathname}?${new URLSearchParams({ categoria: category })}` : pathname
}

export function CatalogList({ products, category }: {
  products: readonly PublicProductProjection[]
  category: string | null
}) {
  const categories = [...new Set(products.map((product) => product.category))]
  const visible = products.filter((product) => category === null || product.category === category)
  return (
    <>
      <h1>Cardápio</h1>
      <nav className="filters" aria-label="Categorias">
        <a href="/cardapio" aria-current={category === null ? 'page' : undefined}>Todos</a>
        {categories.map((key) => (
          <a key={key} href={catalogHref({ category: key })} aria-current={category === key ? 'page' : undefined}>
            {categoryNames[key]}
          </a>
        ))}
      </nav>
      {visible.length === 0 ? <p>Nenhum produto nesta categoria.</p> : (
        <ul className="cards">
          {visible.map((product) => (
            <li className="card" key={product.id}>
              <p className="category">{categoryNames[product.category]}</p>
              <h2>
                <a href={catalogHref({ slug: product.slug, category: category === null ? undefined : product.category })}>
                  {product.name}
                </a>
              </h2>
              <p>{product.description}</p>
              <p>{product.variants.map((variant) => `${variant.nominalVolumeMl} ml`).join(' · ')}</p>
            </li>
          ))}
        </ul>
      )}
    </>
  )
}

function ProductInformation({ title, value }: { title: string; value: ConfirmationProjection }) {
  return (
    <section>
      <h2>{title}</h2>
      {value.state === 'CONFIRMED' && value.items.length > 0
        ? <ul>{value.items.map((item) => <li key={item}>{item}</li>)}</ul>
        : <p>Nenhuma informação disponível neste preview.</p>}
    </section>
  )
}

export function CatalogDetail({ product, sku, returnCategory, renderChannels }: {
  product: PublicProductProjection
  sku?: string
  returnCategory?: ProductCategory
  renderChannels: (sku: string) => ReactNode
}) {
  const selection = resolveVariantSelection(product, sku)
  const selected = selection.kind === 'selected' ? selection.variant : undefined
  const singleVariant = product.variants.length === 1 ? product.variants[0] : undefined
  return (
    <>
      <a href={catalogHref({ category: returnCategory })}>
        {returnCategory ? `Voltar para ${categoryNames[returnCategory]}` : 'Voltar ao cardápio'}
      </a>
      <p className="category">{categoryNames[product.category]}</p>
      <h1>{product.name}</h1>
      <p>{product.description}</p>
      <ProductInformation title="Composição" value={product.composition} />
      <ProductInformation title="Alergênicos" value={product.allergens} />
      {selection.kind === 'not-found' && (
        <>
          <p id="volume-confirmado" tabIndex={-1}>Volume indisponível para este produto.</p>
          {singleVariant && (
            <a href={`${catalogHref({ slug: product.slug, category: returnCategory })}#volume-confirmado`}>
              Usar o volume disponível de {singleVariant.nominalVolumeMl} ml
            </a>
          )}
        </>
      )}
      {product.variants.length > 1 && (
        <form className="volume-form" method="get" action="#volume-confirmado">
          {returnCategory && <input type="hidden" name="categoria" value={returnCategory} />}
          <fieldset>
            <legend>Escolha o volume</legend>
            {product.variants.map((variant) => (
              <label key={variant.sku}>
                <input
                  type="radio"
                  name="volume"
                  value={variant.sku}
                  required
                  defaultChecked={selected?.sku === variant.sku}
                  data-confirmed={selected?.sku === variant.sku ? '' : undefined}
                />
                {variant.nominalVolumeMl} ml
              </label>
            ))}
            <button type="submit">Confirmar volume</button>
          </fieldset>
        </form>
      )}
      {selected ? (
        <>
          <div className="confirmed-volume">
            <p id="volume-confirmado" className="confirmation" tabIndex={-1}>
              Volume selecionado: <strong>{selected.nominalVolumeMl} ml</strong>
            </p>
            {renderChannels(selected.sku)}
          </div>
          {product.variants.length > 1 && <p className="volume-pending">Confirme o novo volume para simular os canais.</p>}
        </>
      ) : product.variants.length > 1 && <p>Selecione um volume para simular os canais.</p>}
    </>
  )
}

export function findCatalogPreviewProduct(products: readonly PublicProductProjection[], slug: string) {
  const product = findProjectedProductBySlug(products, slug)
  return product?.slug === slug ? product : undefined
}
