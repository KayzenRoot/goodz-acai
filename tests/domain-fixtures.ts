import type { LaunchMode } from '../src/domain/contracts'

export const RELEASE_ID = 'test_fixture_release_001'
export const RELEASE_VERSION = '1.0.0'
export const PRODUCT_ID = 'test_fixture_product_001'

export const CHANNEL_FIXTURES = [
  {
    id: 'whatsapp',
    label: 'Canal sintético WhatsApp',
    priority: 5,
    destination: 'https://whatsapp-test.invalid/store/',
    verificationRef: 'test-fixture-whatsapp-reference',
  },
  {
    id: 'ifood',
    label: 'Canal sintético iFood',
    priority: 1,
    destination: 'https://ifood-test.invalid/store/',
    verificationRef: 'test-fixture-ifood-reference',
  },
  {
    id: '99food',
    label: 'Canal sintético 99Food',
    priority: 5,
    destination: 'https://99food-test.invalid/store/',
    verificationRef: 'test-fixture-99food-reference',
  },
] as const

export function createSyntheticProduct(variantCount = 1) {
  const variants = Array.from({ length: variantCount }, (_, index) => {
    const sku = `test_fixture_sku_${String(index + 1).padStart(3, '0')}`
    return {
      sku,
      productId: PRODUCT_ID,
      nominalVolumeMl: 300,
      status: 'PUBLISHED',
      homologation: {
        state: 'APPROVED',
        sku,
        productId: PRODUCT_ID,
        nominalVolumeMl: 300,
        reference: `test-fixture-homologation-${String(index + 1).padStart(3, '0')}`,
      },
    }
  })

  return {
    id: PRODUCT_ID,
    slug: 'produto sintético teste',
    category: 'AUTHORIAL',
    name: 'Produto sintético de teste',
    description: 'Descrição sintética exclusiva de teste.',
    status: 'PUBLISHED',
    composition: { state: 'CONFIRMED', items: ['conteúdo sintético de teste'] },
    allergens: { state: 'CONFIRMED', items: [] },
    assets: [],
    variants,
  }
}

export function createTrustedChannelPolicy() {
  return {
    version: 1,
    destinations: CHANNEL_FIXTURES.map((channel) => ({
      channelId: channel.id,
      destination: channel.destination,
      verificationRef: channel.verificationRef,
    })),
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
  const variants = products.flatMap((product) => product.variants)

  const baseRelease = {
    id: RELEASE_ID,
    version: RELEASE_VERSION,
    mode,
    contentClass: mode === 'PREVIEW' ? 'SYNTHETIC' : mode === 'ACTIVE' ? 'APPROVED' : 'EMPTY',
    products,
    channels,
    publicationAllowlist: { version: 1, entries: [] },
    contentAuthorization:
      mode === 'ACTIVE'
        ? {
            state: 'APPROVED',
            releaseId: RELEASE_ID,
            releaseVersion: RELEASE_VERSION,
            productIds: products.map((product) => product.id),
            skus: variants.map((variant) => variant.sku),
            assets: [],
            reference: 'test-fixture-content-approval',
          }
        : null,
    operationsAuthorization:
      mode === 'PRE_LAUNCH'
        ? null
        : {
            state: 'APPROVED',
            releaseId: RELEASE_ID,
            releaseVersion: RELEASE_VERSION,
            channels: CHANNEL_FIXTURES.map((channel) => ({
              state: 'APPROVED',
              channelId: channel.id,
              destination: channel.destination,
              verificationRef: channel.verificationRef,
              reference: `test-fixture-operation-${channel.id}`,
            })),
            reference: 'test-fixture-operation-approval',
          },
  }
  return Object.assign(baseRelease, overrides, { channels: overrides.channels ?? channels })
}
