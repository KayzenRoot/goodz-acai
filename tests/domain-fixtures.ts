import exportFixtureMarkers from './export-fixture-markers.json'
import type { CommercialOperationalGates, LaunchMode } from '../src/domain/contracts'
import { resolveLaunch } from '../src/domain/launch-policy'

export const EXPORT_FIXTURE_MARKERS = exportFixtureMarkers
export const RELEASE_ID = EXPORT_FIXTURE_MARKERS.releaseId
export const RELEASE_VERSION = '1.0.0'
export const PRODUCT_ID = EXPORT_FIXTURE_MARKERS.productId

export const CHANNEL_FIXTURES = [
  {
    id: 'whatsapp',
    label: 'Canal sintético WhatsApp',
    priority: 5,
    destination: `https://${EXPORT_FIXTURE_MARKERS.channelHosts[0]}/store/`,
    verificationRef: 'test-fixture-whatsapp-reference',
  },
  {
    id: 'ifood',
    label: 'Canal sintético iFood',
    priority: 1,
    destination: `https://${EXPORT_FIXTURE_MARKERS.channelHosts[1]}/store/`,
    verificationRef: 'test-fixture-ifood-reference',
  },
  {
    id: '99food',
    label: 'Canal sintético 99Food',
    priority: 5,
    destination: `https://${EXPORT_FIXTURE_MARKERS.channelHosts[2]}/store/`,
    verificationRef: 'test-fixture-99food-reference',
  },
] as const

export function createSyntheticProduct(variantCount = 1) {
  const variants = Array.from({ length: variantCount }, (_, index) => ({
    sku: `${EXPORT_FIXTURE_MARKERS.skuPrefix}${String(index + 1).padStart(3, '0')}`,
    productId: PRODUCT_ID,
    nominalVolumeMl: 300,
    status: 'PUBLISHED',
  }))

  return {
    id: PRODUCT_ID,
    slug: EXPORT_FIXTURE_MARKERS.slug,
    category: 'AUTHORIAL',
    name: EXPORT_FIXTURE_MARKERS.productName,
    description: EXPORT_FIXTURE_MARKERS.description,
    status: 'PUBLISHED',
    composition: { state: 'CONFIRMED', items: [EXPORT_FIXTURE_MARKERS.composition] },
    allergens: { state: 'CONFIRMED', items: [EXPORT_FIXTURE_MARKERS.allergen] },
    assets: [],
    variants,
  }
}

function homologationPublicContent(
  product: ReturnType<typeof createSyntheticProduct>,
  variant: ReturnType<typeof createSyntheticProduct>['variants'][number],
) {
  return {
    product: {
      id: product.id,
      slug: product.slug,
      category: product.category,
      name: product.name,
      description: product.description,
      composition: product.composition,
      allergens: product.allergens,
      assets: product.assets,
    },
    variant: {
      productId: variant.productId,
      sku: variant.sku,
      nominalVolumeMl: variant.nominalVolumeMl,
    },
  }
}

const GATE_NAMES = [
  'productIdentification',
  'publicContent',
  'photosAndLicenses',
  'volumes',
  'allergens',
  'commercialTerms',
  'operations',
  'deliveryConditions',
  'serviceConditions',
  'regularization',
  'channelOwnership',
  'ownerAuthorization',
  'releaseAcceptance',
  'releaseSmoke',
] as const

export function createTrustedChannelPolicy() {
  return {
    version: 1 as const,
    destinations: CHANNEL_FIXTURES.map((channel) => ({
      channelId: channel.id,
      destination: channel.destination,
      verificationRef: channel.verificationRef,
    })),
  }
}

/** A separate test-only reviewed snapshot; it never aliases candidate objects. */
export function createTrustedAuthorizationSnapshot(options: {
  approvedProducts?: ReturnType<typeof createSyntheticProduct>[]
  contentState?: 'APPROVED' | 'REVOKED'
  operationsState?: 'APPROVED' | 'REVOKED'
} = {}) {
  const approvedProducts = structuredClone(options.approvedProducts ?? [createSyntheticProduct()])
  const gates = Object.fromEntries(
    GATE_NAMES.map((name) => [
      name,
      {
        state: 'APPROVED',
        releaseId: RELEASE_ID,
        releaseVersion: RELEASE_VERSION,
        reference: `test-fixture-gate-${name}`,
      },
    ]),
  ) as CommercialOperationalGates

  return {
    content: {
      state: options.contentState ?? 'APPROVED',
      releaseId: RELEASE_ID,
      releaseVersion: RELEASE_VERSION,
      approvedProducts,
      homologations: approvedProducts.flatMap((product) =>
        product.variants.map((variant) => ({
          state: variant.status === 'REVOKED' ? 'REVOKED' : 'APPROVED',
          releaseId: RELEASE_ID,
          releaseVersion: RELEASE_VERSION,
          sku: variant.sku,
          productId: product.id,
          nominalVolumeMl: variant.nominalVolumeMl,
          publicContent: structuredClone(homologationPublicContent(product, variant)),
          reference: `test-fixture-homologation-${variant.sku}`,
        })),
      ),
      reference: 'test-fixture-content-approval',
    },
    operations: {
      state: options.operationsState ?? 'APPROVED',
      releaseId: RELEASE_ID,
      releaseVersion: RELEASE_VERSION,
      gates,
      channels: CHANNEL_FIXTURES.map((channel) => ({
        state: 'APPROVED' as const,
        channelId: channel.id,
        destination: channel.destination,
        verificationRef: channel.verificationRef,
        reference: `test-fixture-operation-${channel.id}`,
      })),
      reference: 'test-fixture-operation-approval',
    },
  }
}

export function createRelease(
  mode: LaunchMode,
  channelMask: number,
  overrides: Record<string, unknown> = {},
) {
  const hasSyntheticCatalog = mode !== 'PRE_LAUNCH'
  const products = hasSyntheticCatalog ? [createSyntheticProduct()] : []
  const channels = CHANNEL_FIXTURES.map((channel, index) => ({
    ...channel,
    enabled: (channelMask & (1 << index)) !== 0,
  }))
  return Object.assign(
    {
      id: RELEASE_ID,
      version: RELEASE_VERSION,
      mode,
      contentClass: mode === 'PREVIEW' ? 'SYNTHETIC' : mode === 'ACTIVE' ? 'PUBLIC_CANDIDATE' : 'EMPTY',
      products,
      channels,
      publicationAllowlist: { version: 1, entries: [] },
    },
    overrides,
    { channels: overrides.channels ?? channels },
  )
}

export function resolveFixtureLaunch(
  release: unknown,
  authorization = createTrustedAuthorizationSnapshot(),
) {
  return resolveLaunch(release, authorization, createTrustedChannelPolicy())
}
