import { describe, expect, it } from 'vitest'
import {
  CatalogSchema,
  HomologationEvidenceSchema,
  PublicProductSchema,
  ReleaseCandidateSchema,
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
  type LaunchContext,
} from '../src/domain/launch-policy'
import { resolveEligibleChannelIds } from '../src/domain/channels'
import {
  CHANNEL_FIXTURES,
  PRODUCT_ID,
  RELEASE_ID,
  RELEASE_VERSION,
  EXPORT_FIXTURE_MARKERS,
  createRelease,
  createSyntheticProduct,
  createTrustedAuthorizationSnapshot,
  createTrustedChannelPolicy,
  resolveFixtureLaunch,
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
      const context = resolveFixtureLaunch(createRelease(mode, mask))
      const action = resolveGeneralChannelAction(context)

      expect(context.state).toBe(expectedState)
      expect(context.products).toHaveLength(expectedProductCount)
      expect(action.kind).toBe(expectedAction.kind)
      expect(actionChannelIds(action)).toEqual(expectedAction.channelIds)
      if (mode !== 'ACTIVE') {
        expect(action).toEqual({ kind: 'none', channels: [] })
      }
    },
  )

  it('channel domain returns ordered authorized IDs without exposing destinations', () => {
    const candidate = createRelease('ACTIVE', 7)
    const snapshot = createTrustedAuthorizationSnapshot()
    const eligibleIds = resolveEligibleChannelIds(
      candidate.channels,
      createTrustedChannelPolicy(),
      snapshot.operations,
      RELEASE_ID,
      RELEASE_VERSION,
    )

    expect(eligibleIds).toEqual(['ifood', '99food', 'whatsapp'])
    expect(JSON.stringify(eligibleIds)).not.toContain('https://')
  })
})

describe('strict catalog and safe projection', () => {
  it('rejects unknown commercial fields and preserves strict boundaries', () => {
    const product = { ...createSyntheticProduct(), price: 100 }
    const pricedVariant = createSyntheticProduct()
    Reflect.set(pricedVariant.variants[0], 'price', 100)
    expect(PublicProductSchema.safeParse(product).success).toBe(false)
    expect(PublicProductSchema.safeParse(pricedVariant).success).toBe(false)
    expect(ReleaseCandidateSchema.safeParse({ ...createRelease('ACTIVE', 1), preview: true }).success).toBe(false)
  })

  it('rejects duplicate IDs, normalized slug collisions, and duplicate SKUs', () => {
    const first = createSyntheticProduct()
    const duplicateId = { ...createSyntheticProduct(), slug: 'outro produto sintético' }
    const duplicateSlug = {
      ...createSyntheticProduct(),
      id: 'test_fixture_product_002',
      slug: EXPORT_FIXTURE_MARKERS.normalizedSlug,
      variants: [],
    }
    const duplicateSku = createSyntheticProduct(2)
    duplicateSku.variants[1].sku = duplicateSku.variants[0].sku.toUpperCase()

    expect(validateCatalog([first, duplicateId]).success).toBe(false)
    expect(validateCatalog([first, duplicateSlug]).success).toBe(false)
    expect(validateCatalog([duplicateSku]).success).toBe(false)
    expect(normalizeStableId('TEST_fixture_id')).toBe(normalizeStableId('test_fixture_id'))
  })

  it('rejects an orphan variant relation and unhomologated or unsupported volume', () => {
    const orphan = createSyntheticProduct()
    orphan.variants[0].productId = 'test_fixture_other_product'
    const unsupportedVolume = createSyntheticProduct()
    unsupportedVolume.variants[0].nominalVolumeMl = 350
    const pendingSnapshot = createTrustedAuthorizationSnapshot()
    const pendingEvidence = pendingSnapshot.content?.homologations[0]
    if (!pendingEvidence) throw new Error('synthetic homologation fixture missing')
    pendingEvidence.state = 'APPROVED'
    Reflect.set(pendingEvidence, 'reference', undefined)

    expect(CatalogSchema.safeParse([orphan]).success).toBe(false)
    expect(PublicProductSchema.safeParse(unsupportedVolume).success).toBe(false)
    expect(HomologationEvidenceSchema.safeParse(pendingEvidence).success).toBe(false)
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
    const context = resolveFixtureLaunch(release)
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
    const context = resolveFixtureLaunch(createRelease('ACTIVE', 1))
    expect(findProjectedProductBySlug(context.products, 'not-present')).toBeUndefined()
    expect(resolveContextualChannelAction(context, 'not-present').kind).toBe('not-found')
  })

  it('requires explicit selection for multiple variants and rejects a foreign SKU', () => {
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    products[0] = createSyntheticProduct(2)
    const authorization = createTrustedAuthorizationSnapshot({
      approvedProducts: [createSyntheticProduct(2)],
    })
    const context = resolveLaunch(release, authorization, createTrustedChannelPolicy())
    const withoutSelection = resolveContextualChannelAction(context, 'produto-sintetico-teste')
    const withSelection = resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_sku_002')
    const withForeignSku = resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_foreign_sku')

    expect(withoutSelection.kind).toBe('selection-required')
    expect(withSelection.kind).toBe('ready')
    expect(withForeignSku.kind).toBe('not-found')
  })

  it('auto-selects one eligible variant but rejects a mismatched selection', () => {
    const context = resolveFixtureLaunch(createRelease('ACTIVE', 1))
    expect(resolveVariantSelection(context.products[0]).kind).toBe('selected')
    expect(resolveContextualChannelAction(context, 'produto-sintetico-teste', 'test_fixture_foreign_sku').kind).toBe('not-found')
  })

  it('does not project a revoked variant or a product without an eligible variant', () => {
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    const product = products[0]
    const variants = product.variants as Array<Record<string, unknown>>
    variants[0] = { ...variants[0], status: 'REVOKED' }
    const authorization = createTrustedAuthorizationSnapshot({
      approvedProducts: [structuredClone(product) as ReturnType<typeof createSyntheticProduct>],
    })
    const context = resolveLaunch(release, authorization, createTrustedChannelPolicy())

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
      metadata_review: {
        reference: 'docs/website/DECISIONS_LEDGER.md#asset-metadata-review-synthetic-001',
        sha256: 'a'.repeat(64),
      },
      authorization: {
        reference: 'docs/website/DECISIONS_LEDGER.md#asset-publication-authorization-synthetic-001',
        sha256: 'a'.repeat(64),
      },
    }
    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    products[0].assets = [asset]
    Reflect.set(release, 'publicationAllowlist', { version: 1, entries: [entry] })
    const approvedProduct = structuredClone(products[0]) as ReturnType<typeof createSyntheticProduct>
    const authorization = createTrustedAuthorizationSnapshot({ approvedProducts: [approvedProduct] })

    const approved = resolveLaunch(release, authorization, createTrustedChannelPolicy())
    expect(approved.products[0].assets).toEqual([asset])

    const unapproved = resolveLaunch(
      release,
      createTrustedAuthorizationSnapshot(),
      createTrustedChannelPolicy(),
    )
    expect(unapproved.state).toBe('BLOCKED')
    expect(unapproved.reason).toBe('approved_content_mismatch')

    Reflect.set(release.publicationAllowlist.entries[0], 'sha256', 'b'.repeat(64))
    const mismatchedHash = resolveLaunch(release, authorization, createTrustedChannelPolicy())
    expect(mismatchedHash.products[0].assets).toEqual([])
  })
})

describe('fail-closed launch configuration and channel authorization', () => {
  it('blocks invalid modes and missing, empty or revoked trusted approvals', () => {
    const invalidMode = { ...createRelease('ACTIVE', 1), mode: 'COMMERCE' }
    expect(
      resolveLaunch(
        invalidMode,
        createTrustedAuthorizationSnapshot(),
        createTrustedChannelPolicy(),
      ).reason,
    ).toBe('invalid_configuration')

    const release = createRelease('ACTIVE', 1)
    const approved = createTrustedAuthorizationSnapshot()
    const noContent = { ...approved, content: null }
    const revokedContent = createTrustedAuthorizationSnapshot({ contentState: 'REVOKED' })
    const revokedOperations = createTrustedAuthorizationSnapshot({ operationsState: 'REVOKED' })

    expect(resolveLaunch(release, noContent, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(release, revokedContent, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(release, revokedOperations, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(release, undefined, createTrustedChannelPolicy()).state).toBe('BLOCKED')
  })

  it('requires trusted evidence IDs and versions to match the candidate release', () => {
    const release = createRelease('ACTIVE', 1)
    const wrongContentVersion = createTrustedAuthorizationSnapshot()
    if (!wrongContentVersion.content) throw new Error('content fixture missing')
    wrongContentVersion.content.releaseVersion = '2.0.0'
    const wrongOperationsRelease = createTrustedAuthorizationSnapshot()
    if (!wrongOperationsRelease.operations) throw new Error('operations fixture missing')
    wrongOperationsRelease.operations.releaseId = 'test_fixture_other_release'

    expect(resolveLaunch(release, wrongContentVersion, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    expect(resolveLaunch(release, wrongOperationsRelease, createTrustedChannelPolicy()).state).toBe('BLOCKED')
  })

  it('blocks ACTIVE with no eligible product or no eligible channel', () => {
    const emptyProduct = createRelease('ACTIVE', 1, { products: [] })
    const noChannels = createRelease('ACTIVE', 0)
    const emptyCatalogAuthorization = createTrustedAuthorizationSnapshot({ approvedProducts: [] })

    expect(
      resolveLaunch(emptyProduct, emptyCatalogAuthorization, createTrustedChannelPolicy()).reason,
    ).toBe('no_eligible_product')
    expect(resolveFixtureLaunch(noChannels).reason).toBe('no_eligible_channel')
    expect(resolveGeneralChannelAction(resolveFixtureLaunch(noChannels))).toEqual({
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
      expect(ReleaseCandidateSchema.safeParse(changed).success, destination).toBe(false)
    }
  })

  it('requires a trusted exact URL, channel ID, and verification reference', () => {
    const attackerDestination = 'https://whatsapp-test.invalid.evil/store/'
    const release = replaceChannelDestination(createRelease('ACTIVE', 1), attackerDestination)
    const mismatchedPolicy = createTrustedChannelPolicy()
    expect(resolveLaunch(release, createTrustedAuthorizationSnapshot(), mismatchedPolicy).state).toBe('BLOCKED')

    const disabledVerification = createRelease('ACTIVE', 1)
    const channels = disabledVerification.channels as Array<Record<string, unknown>>
    channels[0].verificationRef = 'test-fixture-untrusted-reference'
    expect(resolveFixtureLaunch(disabledVerification).state).toBe('BLOCKED')

    const changedPath = replaceChannelDestination(
      createRelease('ACTIVE', 1),
      'https://whatsapp-test.invalid/other-store/',
    )
    expect(resolveFixtureLaunch(changedPath).state).toBe('BLOCKED')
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

    expect(ReleaseCandidateSchema.safeParse(unknownChannel).success).toBe(false)
    expect(ReleaseCandidateSchema.safeParse(fractionalPriority).success).toBe(false)
    expect(ReleaseCandidateSchema.safeParse(missingVerification).success).toBe(false)
    expect(ReleaseCandidateSchema.safeParse(duplicateChannel).success).toBe(false)
  })

  it('removes a channel revoked after its earlier authorization', () => {
    const release = createRelease('ACTIVE', 1)
    const authorization = createTrustedAuthorizationSnapshot()
    const grants = authorization.operations?.channels as Array<Record<string, unknown>> | undefined
    if (!grants) throw new Error('operation channel fixture missing')
    grants[0].state = 'REVOKED'
    grants[0].reference = 'test-fixture-channel-revocation'
    const context = resolveLaunch(release, authorization, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('no_eligible_channel')
    expect(resolveGeneralChannelAction(context).kind).toBe('none')
  })

  it('keeps PREVIEW synthetic and PRE_LAUNCH empty even with enabled channels', () => {
    const preview = createRelease('PREVIEW', 7, { contentClass: 'PUBLIC_CANDIDATE' })
    const prelaunch = createRelease('PRE_LAUNCH', 7)

    expect(resolveFixtureLaunch(preview).state).toBe('BLOCKED')
    const prelaunchContext = resolveFixtureLaunch(prelaunch)
    expect(prelaunchContext.state).toBe('PRE_LAUNCH')
    expect(prelaunchContext.products).toEqual([])
    expect(resolveGeneralChannelAction(prelaunchContext)).toEqual({ kind: 'none', channels: [] })
  })

  it('does not expose destinations before a valid contextual variant selection', () => {
    const release = createRelease('ACTIVE', 3)
    const products = release.products as Array<Record<string, unknown>>
    products[0] = createSyntheticProduct(2)
    const authorization = createTrustedAuthorizationSnapshot({
      approvedProducts: [createSyntheticProduct(2)],
    })
    const context = resolveLaunch(release, authorization, createTrustedChannelPolicy())
    const result = resolveContextualChannelAction(context, 'produto-sintetico-teste')

    expect(result.kind).toBe('selection-required')
    expect(JSON.stringify(result)).not.toContain('https://')
  })
})

describe('trusted authorization is bound to exact public content', () => {
  it.each([
    ['product ID', (release: Record<string, unknown>) => {
      const product = (release.products as Array<Record<string, unknown>>)[0]
      product.id = 'test_fixture_product_changed'
      ;((product.variants as Array<Record<string, unknown>>)[0]).productId = 'test_fixture_product_changed'
    }],
    ['product name', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].name = 'Nome alterado' }],
    ['description', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].description = 'Descrição alterada' }],
    ['slug', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].slug = 'slug-alterado' }],
    ['category', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].category = 'PURE' }],
    ['composition', (release: Record<string, unknown>) => { ((release.products as Array<Record<string, unknown>>)[0].composition as Record<string, unknown>).items = ['composição alterada'] }],
    ['allergens', (release: Record<string, unknown>) => { ((release.products as Array<Record<string, unknown>>)[0].allergens as Record<string, unknown>).items = ['alergênico alterado'] }],
    ['SKU', (release: Record<string, unknown>) => { ((((release.products as Array<Record<string, unknown>>)[0].variants as Array<Record<string, unknown>>)[0])).sku = 'test_fixture_sku_changed' }],
    ['volume', (release: Record<string, unknown>) => { ((((release.products as Array<Record<string, unknown>>)[0].variants as Array<Record<string, unknown>>)[0])).nominalVolumeMl = 500 }],
    ['product status', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].status = 'DRAFT' }],
    ['variant status', (release: Record<string, unknown>) => { ((((release.products as Array<Record<string, unknown>>)[0].variants as Array<Record<string, unknown>>)[0])).status = 'DRAFT' }],
    ['asset reference', (release: Record<string, unknown>) => { (release.products as Array<Record<string, unknown>>)[0].assets = [{ path: 'public/changed.svg', sha256: 'b'.repeat(64) }] }],
  ])('blocks a candidate changed after approval: %s', (_field, mutate) => {
    const candidate = createRelease('ACTIVE', 1)
    const trustedSnapshot = createTrustedAuthorizationSnapshot()
    mutate(candidate)

    const context = resolveLaunch(candidate, trustedSnapshot, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('approved_content_mismatch')
    expect(resolveGeneralChannelAction(context)).toEqual({ kind: 'none', channels: [] })
  })

  it('blocks volume and homologation changes made together while the approved content snapshot stays fixed', () => {
    const candidate = createRelease('ACTIVE', 1)
    const trustedSnapshot = createTrustedAuthorizationSnapshot()
    const variant = (((candidate.products as Array<Record<string, unknown>>)[0].variants as Array<Record<string, unknown>>)[0])
    variant.nominalVolumeMl = 500
    const evidence = trustedSnapshot.content?.homologations[0]
    if (!evidence) throw new Error('synthetic homologation fixture missing')
    evidence.nominalVolumeMl = 500
    evidence.publicContent.variant.nominalVolumeMl = 500

    const context = resolveLaunch(candidate, trustedSnapshot, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('approved_content_mismatch')
  })

  it('rejects candidate self-approval and remains blocked without a separate trusted snapshot', () => {
    const candidate = {
      ...createRelease('ACTIVE', 1),
      contentAuthorization: {
        state: 'APPROVED',
        releaseId: RELEASE_ID,
        releaseVersion: RELEASE_VERSION,
        reference: 'self-declared-test-approval',
      },
    }
    const emptyTrustedSnapshot = { content: null, operations: null }

    expect(ReleaseCandidateSchema.safeParse(candidate).success).toBe(false)
    expect(
      resolveLaunch(candidate, emptyTrustedSnapshot, createTrustedChannelPolicy()).state,
    ).toBe('BLOCKED')
  })

  it('requires every explicit commercial and operational gate to be approved and release-scoped', () => {
    const candidate = createRelease('ACTIVE', 1)
    const missingGate = createTrustedAuthorizationSnapshot()
    if (!missingGate.operations) throw new Error('operation fixture missing')
    Reflect.deleteProperty(missingGate.operations.gates, 'regularization')

    const pendingGate = createTrustedAuthorizationSnapshot()
    const regularization = pendingGate.operations?.gates.regularization
    if (!regularization) throw new Error('regularization gate fixture missing')
    regularization.state = 'PENDING'
    Reflect.deleteProperty(regularization, 'reference')

    const revokedGate = createTrustedAuthorizationSnapshot()
    const delivery = revokedGate.operations?.gates.deliveryConditions
    if (!delivery) throw new Error('delivery gate fixture missing')
    delivery.state = 'REVOKED'

    const wrongScopeGate = createTrustedAuthorizationSnapshot()
    const owner = wrongScopeGate.operations?.gates.ownerAuthorization
    if (!owner) throw new Error('owner gate fixture missing')
    owner.releaseVersion = '2.0.0'

    for (const evidence of [missingGate, pendingGate, revokedGate, wrongScopeGate]) {
      expect(resolveLaunch(candidate, evidence, createTrustedChannelPolicy()).state).toBe('BLOCKED')
    }

    const gateNames = [
      'productIdentification', 'publicContent', 'photosAndLicenses', 'volumes', 'allergens',
      'commercialTerms', 'operations', 'deliveryConditions', 'serviceConditions', 'regularization', 'channelOwnership',
      'ownerAuthorization', 'releaseAcceptance', 'releaseSmoke',
    ] as const
    for (const gateName of gateNames) {
      const missing = createTrustedAuthorizationSnapshot()
      if (!missing.operations) throw new Error('operation fixture missing')
      Reflect.deleteProperty(missing.operations.gates, gateName)
      expect(resolveLaunch(candidate, missing, createTrustedChannelPolicy()).state, gateName).toBe('BLOCKED')

      const revoked = createTrustedAuthorizationSnapshot()
      const gate = revoked.operations?.gates[gateName]
      if (!gate) throw new Error(`${gateName} fixture missing`)
      gate.state = 'REVOKED'
      expect(resolveLaunch(candidate, revoked, createTrustedChannelPolicy()).state, gateName).toBe('BLOCKED')
    }
  })

  it('rejects homologation evidence for a changed public snapshot and revoked SKU', () => {
    const candidate = createRelease('ACTIVE', 1)
    const trustedSnapshot = createTrustedAuthorizationSnapshot()
    const homologation = trustedSnapshot.content?.homologations[0]
    if (!homologation) throw new Error('synthetic homologation fixture missing')
    homologation.state = 'REVOKED'

    const context = resolveLaunch(candidate, trustedSnapshot, createTrustedChannelPolicy())

    expect(context.state).toBe('BLOCKED')
    expect(context.reason).toBe('no_eligible_product')

    const changedEvidence = createTrustedAuthorizationSnapshot()
    const approval = changedEvidence.content?.homologations[0]
    if (!approval) throw new Error('synthetic homologation fixture missing')
    approval.publicContent.product.allergens.items = ['alergênico alterado no espelho']
    const changedContext = resolveLaunch(
      createRelease('ACTIVE', 1),
      changedEvidence,
      createTrustedChannelPolicy(),
    )
    expect(changedContext.state).toBe('BLOCKED')
    expect(changedContext.reason).toBe('no_eligible_product')
  })
})

describe('resolved launch boundary is opaque and immutable at runtime', () => {
  it('rejects a fabricated ACTIVE context and a copied context handle', () => {
    const resolved = resolveFixtureLaunch(createRelease('ACTIVE', 1))
    const fabricated = {
      mode: 'ACTIVE',
      state: 'ACTIVE',
      products: resolved.products,
      channels: [{ id: 'whatsapp', destination: 'https://forged.invalid/' }],
    }
    const copied = { ...resolved }

    expect(resolveGeneralChannelAction(fabricated as unknown as LaunchContext)).toEqual({
      kind: 'none',
      channels: [],
    })
    expect(resolveGeneralChannelAction(copied as LaunchContext)).toEqual({
      kind: 'none',
      channels: [],
    })
    expect(
      resolveContextualChannelAction(fabricated as unknown as LaunchContext, EXPORT_FIXTURE_MARKERS.slug).kind,
    ).toBe('unavailable')
  })

  it('freezes the resolved view and keeps decisions bound to the validated snapshot', () => {
    const candidate = createRelease('ACTIVE', 1)
    const authorization = createTrustedAuthorizationSnapshot()
    const policy = createTrustedChannelPolicy()
    const context = resolveLaunch(candidate, authorization, policy)
    const originalName = context.products[0].name

    expect(context).not.toHaveProperty('channels')
    expect(Reflect.set(context, 'state', 'BLOCKED')).toBe(false)
    expect(Reflect.set(context.products[0], 'name', 'Nome posterior')).toBe(false)
    expect(Reflect.set(context.products[0].variants[0], 'sku', 'test_fixture_changed_sku')).toBe(false)
    ;(candidate.products as Array<Record<string, unknown>>)[0].name = 'Candidato alterado depois da resolução'
    ;(candidate.channels as Array<Record<string, unknown>>)[0].destination = 'https://forged.invalid/'
    const approvedChannel = authorization.operations?.channels[0]
    if (!approvedChannel) throw new Error('operation channel fixture missing')
    Reflect.set(approvedChannel, 'destination', 'https://forged.invalid/')
    Reflect.set(policy.destinations[0], 'destination', 'https://forged.invalid/')

    const action = resolveGeneralChannelAction(context)
    expect(action.kind).toBe('direct')
    if (action.kind === 'direct') {
      expect(Reflect.set(action.channel, 'destination', 'https://forged.invalid/')).toBe(false)
      expect(action.channel.destination).toBe(CHANNEL_FIXTURES[0].destination)
    }
    expect(context.products[0].name).toBe(originalName)
    expect(resolveContextualChannelAction(context, EXPORT_FIXTURE_MARKERS.slug).kind).toBe('ready')
  })
})

describe('bootstrap build boundary', () => {
  it('loads the real empty prelaunch configuration with no allowlist entries', async () => {
    const { bootstrapRelease, bootstrapStatus, trustedAuthorizationSnapshot, trustedChannelPolicy, validateBootstrapRelease } = await import(
      '../src/content/release'
    )
    expect(bootstrapStatus).toEqual({ state: 'PRE_LAUNCH', label: 'Ambiente técnico' })
    expect(bootstrapRelease.products).toEqual([])
    expect(bootstrapRelease.channels).toEqual([])
    expect(bootstrapRelease.publicationAllowlist.entries).toEqual([])
    expect(trustedAuthorizationSnapshot).toEqual({ content: null, operations: null })
    expect(Object.isFrozen(trustedAuthorizationSnapshot)).toBe(true)
    expect(Reflect.set(trustedAuthorizationSnapshot, 'content', {})).toBe(false)
    expect(trustedChannelPolicy.destinations).toEqual([])
    expect(Object.isFrozen(trustedChannelPolicy.destinations)).toBe(true)
    expect(validateBootstrapRelease()).toEqual(bootstrapStatus)
  })

  it('rejects a bootstrap configuration containing synthetic commercial data', async () => {
    const { bootstrapRelease, trustedAuthorizationSnapshot, trustedChannelPolicy } = await import('../src/content/release')
    const { assertNonCommercialBootstrap } = await import('../src/domain/launch-policy')
    const contaminated = {
      ...bootstrapRelease,
      mode: 'ACTIVE',
      contentClass: 'SYNTHETIC',
      products: [createSyntheticProduct()],
    }

    expect(() => assertNonCommercialBootstrap(contaminated, trustedAuthorizationSnapshot, trustedChannelPolicy)).toThrow(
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
    expect(product.id).toBe(EXPORT_FIXTURE_MARKERS.productId)
    expect(product.variants[0].sku).toBe(EXPORT_FIXTURE_MARKERS.firstSku)
    expect(product.name).toContain(EXPORT_FIXTURE_MARKERS.sentinel)
    expect(product.composition.items).toContain(EXPORT_FIXTURE_MARKERS.composition)
    expect(product.allergens.items).toContain(EXPORT_FIXTURE_MARKERS.allergen)
  })
})
