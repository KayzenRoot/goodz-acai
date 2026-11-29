import {
  CatalogSchema,
  normalizeSlug,
  type PublicationAllowlist,
  type PublicAssetReference,
  type PublicProduct,
  type PublicVariant,
} from '../contracts'

export type ConfirmationProjection =
  | { state: 'NOT_PROVIDED' }
  | { state: 'UNKNOWN' }
  | { state: 'CONFIRMED'; items: string[] }

export type PublicVariantProjection = {
  sku: string
  productId: string
  nominalVolumeMl: number
}

export type PublicProductProjection = {
  id: string
  slug: string
  category: PublicProduct['category']
  name: string
  description: string
  composition: ConfirmationProjection
  allergens: ConfirmationProjection
  assets: PublicAssetReference[]
  variants: PublicVariantProjection[]
}

export type VariantResolution =
  | { kind: 'selected'; variant: PublicVariantProjection }
  | { kind: 'selection-required'; variants: PublicVariantProjection[] }
  | { kind: 'not-found' }

export function validateCatalog(input: unknown) {
  return CatalogSchema.safeParse(input)
}

function projectConfirmation(
  value: PublicProduct['composition'],
): ConfirmationProjection {
  if (value === undefined) return { state: 'NOT_PROVIDED' }
  if (value.state === 'UNKNOWN') return { state: 'UNKNOWN' }
  return { state: 'CONFIRMED', items: [...value.items] }
}

function isInPublicationAllowlist(
  asset: PublicAssetReference,
  allowlist: PublicationAllowlist,
): boolean {
  return allowlist.entries.some(
    (entry) => entry.path === asset.path && entry.sha256 === asset.sha256,
  )
}

function isInContentAuthorization(
  asset: PublicAssetReference,
  authorizedAssets: readonly PublicAssetReference[],
): boolean {
  return authorizedAssets.some(
    (authorized) => authorized.path === asset.path && authorized.sha256 === asset.sha256,
  )
}

function projectProduct(
  product: PublicProduct,
  variants: readonly PublicVariant[],
  allowedAssets: readonly PublicAssetReference[],
): PublicProductProjection {
  return {
    id: product.id,
    slug: normalizeSlug(product.slug),
    category: product.category,
    name: product.name,
    description: product.description,
    composition: projectConfirmation(product.composition),
    allergens: projectConfirmation(product.allergens),
    assets: allowedAssets.map((asset) => ({ path: asset.path, sha256: asset.sha256 })),
    variants: variants.map((variant) => ({
      sku: variant.sku,
      productId: variant.productId,
      nominalVolumeMl: variant.nominalVolumeMl,
    })),
  }
}

export function projectAuthorizedCatalog(
  products: readonly PublicProduct[],
  authorizedProductIds: readonly string[],
  authorizedSkus: readonly string[],
  authorizedAssets: readonly PublicAssetReference[],
  allowlist: PublicationAllowlist,
): PublicProductProjection[] {
  const productIds = new Set(authorizedProductIds)
  const skus = new Set(authorizedSkus)
  const result: PublicProductProjection[] = []

  for (const product of products) {
    if (
      product.status !== 'PUBLISHED' ||
      !productIds.has(product.id) ||
      product.composition?.state !== 'CONFIRMED' ||
      product.allergens?.state !== 'CONFIRMED'
    ) {
      continue
    }

    const variants = product.variants.filter(
      (variant) =>
        variant.status === 'PUBLISHED' &&
        variant.homologation.state === 'APPROVED' &&
        skus.has(variant.sku),
    )
    if (variants.length === 0) continue

    const assets = product.assets.filter(
      (asset) =>
        isInPublicationAllowlist(asset, allowlist) &&
        isInContentAuthorization(asset, authorizedAssets),
    )
    result.push(projectProduct(product, variants, assets))
  }

  return result
}

export function projectSyntheticPreviewCatalog(
  products: readonly PublicProduct[],
  allowlist: PublicationAllowlist,
): PublicProductProjection[] {
  const result: PublicProductProjection[] = []
  for (const product of products) {
    if (product.status === 'REVOKED') continue
    const variants = product.variants.filter(
      (variant) =>
        variant.status !== 'REVOKED' && variant.homologation.state !== 'REVOKED',
    )
    if (variants.length === 0) continue
    const assets = product.assets.filter((asset) => isInPublicationAllowlist(asset, allowlist))
    result.push(projectProduct(product, variants, assets))
  }
  return result
}

export function findProjectedProductBySlug(
  products: readonly PublicProductProjection[],
  requestedSlug: string,
): PublicProductProjection | undefined {
  const normalized = normalizeSlug(requestedSlug)
  if (!normalized) return undefined
  return products.find((product) => product.slug === normalized)
}

export function resolveVariantSelection(
  product: PublicProductProjection,
  selectedSku?: string,
): VariantResolution {
  if (product.variants.length === 0) return { kind: 'not-found' }
  if (selectedSku !== undefined) {
    const selected = product.variants.find((variant) => variant.sku === selectedSku)
    return selected ? { kind: 'selected', variant: selected } : { kind: 'not-found' }
  }
  if (product.variants.length === 1) {
    return { kind: 'selected', variant: product.variants[0] }
  }
  return { kind: 'selection-required', variants: [...product.variants] }
}
