import { describe, expect, it } from 'vitest'
import {
  CatalogSchema,
  PublicProductSchema,
  PublicReleaseSchema,
  normalizeStableId,
} from '../src/domain/contracts'
import {
  findProjectedProductBySlug,
  resolveVariantSelection,
  validateCatalog,
} from '../src/domain/catalog'
import {
  resolveContextualChannelAction,
  resolveGeneralChannelAction,
  resolveLaunch,
} from '../src/domain/launch-policy'
import {
  CHANNEL_FIXTURES,
  PRODUCT_ID,
  RELEASE_ID,
  RELEASE_VERSION,
  createRelease,
  createSyntheticProduct,
  createTrustedChannelPolicy,
} from './domain-fixtures'

type ExpectedAction = {
  kind: 'none' | 'direct' | 'select'
  channelIds: string[]
}

type MatrixCase = {
  mode: 'PREVIEW' | 'PRE_LAUNCH' | 'ACTIVE'
  mask: number
  expectedState: 'PREVIEW' | 'PRE_LAUNCH' | 'ACTIVE' | 'BLOCKED'
  expectedAction: ExpectedAction
  expectedProductCount: number
}

const MATRIX: MatrixCase[] = [
  { mode: 'PREVIEW', mask: 0, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 1, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 2, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 3, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 4, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 5, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 6, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PREVIEW', mask: 7, expectedState: 'PREVIEW', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 1 },
  { mode: 'PRE_LAUNCH', mask: 0, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 1, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 2, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 3, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 4, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 5, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 6, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'PRE_LAUNCH', mask: 7, expectedState: 'PRE_LAUNCH', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'ACTIVE', mask: 0, expectedState: 'BLOCKED', expectedAction: { kind: 'none', channelIds: [] }, expectedProductCount: 0 },
  { mode: 'ACTIVE', mask: 1, expectedState: 'ACTIVE', expectedAction: { kind: 'direct', channelIds: ['whatsapp'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 2, expectedState: 'ACTIVE', expectedAction: { kind: 'direct', channelIds: ['ifood'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 3, expectedState: 'ACTIVE', expectedAction: { kind: 'select', channelIds: ['ifood', 'whatsapp'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 4, expectedState: 'ACTIVE', expectedAction: { kind: 'direct', channelIds: ['99food'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 5, expectedState: 'ACTIVE', expectedAction: { kind: 'select', channelIds: ['99food', 'whatsapp'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 6, expectedState: 'ACTIVE', expectedAction: { kind: 'select', channelIds: ['ifood', '99food'] }, expectedProductCount: 1 },
  { mode: 'ACTIVE', mask: 7, expectedState: 'ACTIVE', expectedAction: { kind: 'select', channelIds: ['ifood', '99food', 'whatsapp'] }, expectedProductCount: 1 },
]

function actionChannelIds(action: ReturnType<typeof resolveGeneralChannelAction>): string[] {
  if (action.kind === 'none') return []
  if (action.kind === 'direct') return [action.channel.id]
  return action.channels.map((channel) => channel.id)
}

function replaceChannelDestination(release: Record<string, unknown>, destination: string) {
  const channels = release.channels as Array<Record<string, unknown>>
  return {
    ...release,
    channels: channels.map((channel, index) =>
      index === 0 ? { ...channel, destination } : channel,
    ),
  }
}

describe('launch and channel matrix: eight channel subsets per mode', () => {
  it.each(MATRIX)(
    '$mode with channel mask $mask yields $expectedState / $expectedAction.kind',
    ({ mode, mask, expectedState, expectedAction, expectedProductCount }) => {
      const context = resolveLaunch(createRelease(mode, mask), createTrustedChannelPolicy())
      const action = resolveGeneralChannelAction(context)

      expect(context.state).toBe(expectedState)
      expect(context.products).toHaveLength(expectedProductCount)
      expect(action.kind).toBe(expectedAction.kind)
      expect(actionChannelIds(action)).toEqual(expectedAction.channelIds)
      if (mode !== 'ACTIVE') {
        expect(action).toEqual({ kind: 'none', channels: [] })
        expect(context.channels).toEqual([])
      }
    },
  )
})

describe('strict catalog and safe projection', () => {
  it('rejects unknown commercial fields and preserves strict boundaries', () => {
    const product = { ...createSyntheticProduct(), price: 100 }
    expect(PublicProductSchema.safeParse(product).success).toBe(false)
    expect(PublicReleaseSchema.safeParse({ ...createRelease('ACTIVE', 1), preview: true }).success).toBe(false)
  })

  it('rejects duplicate IDs, normalized slug collisions, and duplicate SKUs', () => {
    const first = createSyntheticProduct()
    const duplicateId = { ...createSyntheticProduct(), slug: 'outro produto sintético' }
    const duplicateSlug = {
      ...createSyntheticProduct(),
      id: 'test_fixture_product_002',
      slug: 'Produto   sintético_teste',
      variants: [],
    }
    const duplicateSku = createSyntheticProduct(2)
    duplicateSku.variants[1].sku = duplicateSku.variants[0].sku.toUpperCase()
    duplicateSku.variants[1].homologation.sku = duplicateSku.variants[1].sku

    expect(validateCatalog([first, duplicateId]).success).toBe(false)
    expect(validateCatalog([first, duplicateSlug]).success).toBe(false)
    expect(validateCatalog([duplicateSku]).success).toBe(false)
    expect(normalizeStableId('TEST_fixture_id')).toBe(normalizeStableId('test_fixture_id'))
  })

  it('rejects an orphan variant relation and unhomologated or unsupported volume', () => {
    const orphan = createSyntheticProduct()
    orphan.variants[0].productId = 'test_fixture_other_product'
    orphan.variants[0].homologation.productId = 'test_fixture_other_product'
    const unsupportedVolume = createSyntheticProduct()
    unsupportedVolume.variants[0].nominalVolumeMl = 350
    unsupportedVolume.variants[0].homologation.nominalVolumeMl = 350
    const pendingHomologation = createSyntheticProduct()
    pendingHomologation.variants[0].homologation.state = 'PENDING'
    Reflect.set(pendingHomologation.variants[0].homologation, 'reference', undefined)

    expect(CatalogSchema.safeParse([orphan]).success).toBe(false)
    expect(PublicProductSchema.safeParse(unsupportedVolume).success).toBe(false)
    expect(PublicProductSchema.safeParse(pendingHomologation).success).toBe(false)
  })

  it('distinguishes unknown from confirmed composition and allergens', () => {
    const product = createSyntheticProduct()
    Reflect.set(product, 'composition', { state: 'UNKNOWN' })
    expect(PublicProductSchema.safeParse(product).success).toBe(false)
    Reflect.set(product, 'composition', { state: 'CONFIRMED', items: ['conteúdo sintético de teste'] })
    Reflect.set(product, 'allergens', { state: 'UNKNOWN' })
    expect(PublicProductSchema.safeParse(product).success).toBe(false)
  })

  it('projects only explicit public fields and keeps input immutable', () => {
    const release = createRelease('ACTIVE', 1)
    const before = JSON.stringify(release)
    const context = resolveLaunch(release, createTrustedChannelPolicy())
    const product = context.products[0]

    expect(context.state).toBe('ACTIVE')
    expect(Object.keys(product).sort()).toEqual([
      'allergens', 'assets', 'category', 'composition', 'description', 'id', 'name', 'slug', 'variants',
    ])
    expect(Object.keys(product.variants[0]).sort()).toEqual(['nominalVolumeMl', 'productId', 'sku'])
    expect(product).not.toHaveProperty('status')
    expect(product).not.toHaveProperty('price')
    expect(JSON.stringify(release)).toBe(before)
  })

  it('returns not-found for a missing slug and never falls back', () => {
    const context = resolveLaunch(createRelease('ACTIVE', 1), createTrustedChannelPolicy())
    expect(findProjectedProductBySlug(context.products, 'not-present')).toBeUndefined()
    expect(resolveContextualChannelAction(context, 'not-present').kind).toBe('not-found')
  })

  it('requires explicit selection for multiple variants and rejects a foreign SKU', () => {
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    products[0] = createSyntheticProduct(2)
    const authorization = release.contentAuthorization as Record<string, unknown>
    authorization.skus = (products[0].variants as Array<Record<string, unknown>>).map((variant) => variant.sku)
    const context = resolveLaunch(release, createTrustedChannelPolicy())
    const withoutSelection = resolveContextualChannelAction(context, 'produto-sintetico-teste')
    const withSelection = resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_sku_002')
    const withForeignSku = resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_foreign_sku')

    expect(withoutSelection.kind).toBe('selection-required')
    expect(withSelection.kind).toBe('ready')
    expect(withForeignSku.kind).toBe('not-found')
  })

  it('auto-selects one eligible variant but rejects a mismatched selection', () => {
    const context = resolveLaunch(createRelease('ACTIVE', 1), createTrustedChannelPolicy())
    expect(resolveVariantSelection(context.products[0]).kind).toBe('selected')
    expect(resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_foreign_sku').kind).toBe('not-found')
  })

  it('does not project a revoked variant or a product without an eligible variant', () => {
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    const product = products[0]
    const variants = product.variants as Array<Record<string, unknown>>
    variants[0] = {
      ...variants[0],
      status: 'REVOKED',
      homologation: {
        ...(variants[0].homologation as Record<string, unknown>),
        state: 'REVOKED',
        reference: 'test-fixture-revocation-reference',
      },
    }
    const context = resolveLaunch(release, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('no_eligible_product')
    expect(context.products).toEqual([])
    expect(resolveGeneralChannelAction(context)).toEqual({ kind: 'none', channels: [] })
  })

  it('projects an asset only when both publication allowlist and content authorization match', () => {
    const asset = { path: 'public/test-fixture.svg', sha256: 'a'.repeat(64) }
    const entry = {
      ...asset,
      type: 'image/svg+xml',
      size_bytes: 128,
      origin: 'test-fixture-origin',
      license: 'test-fixture-license',
      purpose: 'Asset sintético exclusivo de teste.',
      metadata_review: 'test-fixture-metadata-review',
      authorization: 'test-fixture-asset-authorization',
    }
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    products[0].assets = [asset]
    Reflect.set(release, 'publicationAllowlist', { version: 1, entries: [entry] })
    const authorization = release.contentAuthorization as Record<string, unknown>
    authorization.assets = [asset]

    const approved = resolveLaunch(release, createTrustedChannelPolicy())
    expect(approved.products[0].assets).toEqual([asset])

    authorization.assets = []
    const unapproved = resolveLaunch(release, createTrustedChannelPolicy())
    expect(unapproved.products[0].assets).toEqual([])

    authorization.assets = [asset]
    Reflect.set(release.publicationAllowlist.entries[0], 'sha256', 'b'.repeat(64))
    const mismatchedHash = resolveLaunch(release, createTrustedChannelPolicy())
    expect(mismatchedHash.products[0].assets).toEqual([])
  })
})

describe('fail-closed launch configuration and channel authorization', () => {
  it('blocks invalid modes and empty or revoked approvals', () => {
    const invalidMode = { ...createRelease('ACTIVE', 1), mode: 'COMMERCE' }
    expect(resolveLaunch(invalidMode, createTrustedChannelPolicy()).reason).toBe('invalid_configuration')

    const noContent = createRelease('ACTIVE', 1, { contentAuthorization: null })
    const revokedContent = createRelease('ACTIVE', 1)
    ;(revokedContent.contentAuthorization as Record<string, unknown>).state = 'REVOKED'
    const revokedOperations = createRelease('ACTIVE', 1)
    ;(revokedOperations.operationsAuthorization as Record<string, unknown>).state = 'REVOKED'

    expect(resolveLaunch(noContent, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(revokedContent, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(revokedOperations, createTrustedChannelPolicy()).state).toBe('BLOCKED')
  })

  it('requires release ID and version to match both approval scopes', () => {
    const wrongContentVersion = createRelease('ACTIVE', 1)
    ;(wrongContentVersion.contentAuthorization as Record<string, unknown>).releaseVersion = '2.0.0'
    const wrongOperationsRelease = createRelease('ACTIVE', 1)
    ;(wrongOperationsRelease.operationsAuthorization as Record<string, unknown>).releaseId = 'test_fixture_other_release'

    expect(resolveLaunch(wrongContentVersion, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(wrongOperationsRelease, createTrustedChannelPolicy()).state).toBe('BLOCKED')
  })

  it('blocks ACTIVE with no eligible product or no eligible channel', () => {
    const emptyProduct = createRelease('ACTIVE', 1, { products: [] })
    const noChannels = createRelease('ACTIVE', 0)

    expect(resolveLaunch(emptyProduct, createTrustedChannelPolicy()).reason).toBe('no_eligible_product')
    expect(resolveLaunch(noChannels, createTrustedChannelPolicy()).reason).toBe('no_eligible_channel')
    expect(resolveGeneralChannelAction(resolveLaunch(noChannels, createTrustedChannelPolicy()))).toEqual({
      kind: 'none',
      channels: [],
    })
  })

  it('rejects unsafe destinations and ambiguous URL forms', () => {
    const unsafeDestinations = [
      'http://whatsapp-test.invalid/store/',
      'javascript:alert(1)',
      'https://user:password' + '@whatsapp-test.invalid/store/',
      'https://whatsapp-test.invalid:8443/store/',
      'https://whatsapp-test.invalid:443/store/',
      'https://whatsapp-test.invalid/store/?mode=test',
      'https://whatsapp-test.invalid/store/#fragment',
      'https://whatsapp-test.invalid/store/%2e%2e/private/',
      'https://whatsapp-test.invalid/store/../private/',
      'https://whatsapp-test.invalid\\store/',
      'https://localhost/store/',
      'https://127.0.0.1/store/',
      'https://whatsapp-test.invalid/store/\u0001',
    ]

    for (const destination of unsafeDestinations) {
      const changed = replaceChannelDestination(createRelease('ACTIVE', 1), destination)
      expect(PublicReleaseSchema.safeParse(changed).success, destination).toBe(false)
    }
  })

  it('requires a trusted exact URL, channel ID, and verification reference', () => {
    const attackerDestination = 'https://whatsapp-test.invalid.evil/store/'
    const release = replaceChannelDestination(createRelease('ACTIVE', 1), attackerDestination)
    const mismatchedPolicy = createTrustedChannelPolicy()
    expect(resolveLaunch(release, mismatchedPolicy).state).toBe('BLOCKED')

    const disabledVerification = createRelease('ACTIVE', 1)
    const channels = disabledVerification.channels as Array<Record<string, unknown>>
    channels[0].verificationRef = 'test-fixture-untrusted-reference'
    expect(resolveLaunch(disabledVerification, createTrustedChannelPolicy()).state).toBe('BLOCKED')

    const changedPath = replaceChannelDestination(
      createRelease('ACTIVE', 1),
      'https://whatsapp-test.invalid/other-store/',
    )
    expect(resolveLaunch(changedPath, createTrustedChannelPolicy()).state).toBe('BLOCKED')
  })

  it('rejects unknown channel IDs, fractional priorities, missing evidence, and duplicate IDs', () => {
    const unknownChannel = createRelease('ACTIVE', 1)
    Reflect.set(unknownChannel.channels[0], 'id', 'other-channel')

    const fractionalPriority = createRelease('ACTIVE', 1)
    Reflect.set(fractionalPriority.channels[0], 'priority', 1.5)

    const missingVerification = createRelease('ACTIVE', 1)
    Reflect.set(missingVerification.channels[0], 'verificationRef', undefined)

    const duplicateChannel = createRelease('ACTIVE', 7)
    Reflect.set(duplicateChannel.channels[2], 'id', 'whatsapp')

    expect(PublicReleaseSchema.safeParse(unknownChannel).success).toBe(false)
    expect(PublicReleaseSchema.safeParse(fractionalPriority).success).toBe(false)
    expect(PublicReleaseSchema.safeParse(missingVerification).success).toBe(false)
    expect(PublicReleaseSchema.safeParse(duplicateChannel).success).toBe(false)
  })

  it('removes a channel revoked after its earlier authorization', () => {
    const release = createRelease('ACTIVE', 1)
    const authorization = release.operationsAuthorization as Record<string, unknown>
    const grants = authorization.channels as Array<Record<string, unknown>>
    grants[0].state = 'REVOKED'
    grants[0].reference = 'test-fixture-channel-revocation'
    const context = resolveLaunch(release, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('no_eligible_channel')
    expect(resolveGeneralChannelAction(context).kind).toBe('none')
  })

  it('keeps PREVIEW synthetic and PRE_LAUNCH empty even with enabled channels', () => {
    const preview = createRelease('PREVIEW', 7, { contentClass: 'APPROVED' })
    const prelaunch = createRelease('PRE_LAUNCH', 7)

    expect(resolveLaunch(preview, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    const prelaunchContext = resolveLaunch(prelaunch, createTrustedChannelPolicy())
    expect(prelaunchContext.state).toBe('PRE_LAUNCH')
    expect(prelaunchContext.products).toEqual([])
    expect(prelaunchContext.channels).toEqual([])
    expect(resolveGeneralChannelAction(prelaunchContext)).toEqual({ kind: 'none', channels: [] })
  })

  it('does not expose destinations before a valid contextual variant selection', () => {
    const release = createRelease('ACTIVE', 3)
    const products = release.products as Array<Record<string, unknown>>
    products[0] = createSyntheticProduct(2)
    const authorization = release.contentAuthorization as Record<string, unknown>
    authorization.skus = (products[0].variants as Array<Record<string, unknown>>).map((variant) => variant.sku)
    const context = resolveLaunch(release, createTrustedChannelPolicy())
    const result = resolveContextualChannelAction(context, 'produto-sintetico-teste')

    expect(result.kind).toBe('selection-required')
    expect(JSON.stringify(result)).not.toContain('https://')
  })
})

describe('bootstrap build boundary', () => {
  it('loads the real empty prelaunch configuration with no allowlist entries', async () => {
    const { bootstrapRelease, bootstrapStatus, trustedChannelPolicy, validateBootstrapRelease } = await import(
      '../src/content/release'
    )
    expect(bootstrapStatus).toEqual({ state: 'PRE_LAUNCH', label: 'Ambiente técnico' })
    expect(bootstrapRelease.products).toEqual([])
    expect(bootstrapRelease.channels).toEqual([])
    expect(bootstrapRelease.publicationAllowlist.entries).toEqual([])
    expect(trustedChannelPolicy.destinations).toEqual([])
    expect(validateBootstrapRelease()).toEqual(bootstrapStatus)
  })

  it('rejects a bootstrap configuration containing synthetic commercial data', async () => {
    const { bootstrapRelease, trustedChannelPolicy } = await import('../src/content/release')
    const { assertNonCommercialBootstrap } = await import('../src/domain/launch-policy')
    const contaminated = {
      ...bootstrapRelease,
      mode: 'ACTIVE',
      contentClass: 'SYNTHETIC',
      products: [createSyntheticProduct()],
    }

    expect(() => assertNonCommercialBootstrap(contaminated, trustedChannelPolicy)).toThrow(
      'Bootstrap must remain empty and non-commercial',
    )
  })
})

describe('fixture identities remain test-only', () => {
  it('uses synthetic IDs and does not derive SKUs from public product text', () => {
    const product = createSyntheticProduct()
    expect(product.id).toContain('test_fixture')
    expect(product.variants[0].sku).toContain('test_fixture')
    expect(product.variants[0].sku).not.toContain(product.name)
    expect(PRODUCT_ID).toBe(product.id)
    expect(RELEASE_ID).toContain('test_fixture')
    expect(RELEASE_VERSION).toBe('1.0.0')
    expect(CHANNEL_FIXTURES.every((channel) => channel.destination.endsWith('.invalid/store/'))).toBe(true)
  })
})
