import {
  ReleaseCandidateSchema,
  TrustedAuthorizationSnapshotSchema,
  TrustedChannelPolicySchema,
  type HomologationPublicContent,
  type PublicProduct,
  type ReleaseCandidate,
  type TrustedAuthorizationSnapshot,
} from '../contracts'
import {
  findProjectedProductBySlug,
  projectAuthorizedCatalog,
  projectSyntheticPreviewCatalog,
  resolveVariantSelection,
  type PublicProductProjection,
  type PublicVariantProjection,
} from '../catalog'
import { resolveEligibleChannelIds, type ChannelAction, type EligibleChannel } from '../channels'

export type LaunchState = 'PREVIEW' | 'PRE_LAUNCH' | 'ACTIVE' | 'BLOCKED'

export type LaunchBlockReason =
  | 'invalid_configuration'
  | 'preview_requires_synthetic_content'
  | 'approval_missing_or_revoked'
  | 'approved_content_mismatch'
  | 'no_eligible_product'
  | 'no_eligible_channel'

/**
 * Public read-only view returned by resolveLaunch. Application decisions must
 * use the exported action resolvers, which accept only handles created by this
 * module during successful resolution.
 */
export type LaunchContext = Readonly<{
  mode: ReleaseCandidate['mode'] | null
  state: LaunchState
  reason?: LaunchBlockReason
  products: readonly PublicProductProjection[]
}>

export type ContextualResolution =
  | { kind: 'unavailable'; action: { kind: 'none'; channels: [] } }
  | { kind: 'not-found' }
  | { kind: 'selection-required'; product: PublicProductProjection; variants: PublicVariantProjection[] }
  | {
      kind: 'ready'
      product: PublicProductProjection
      variant: PublicVariantProjection
      action: ChannelAction
    }

type ResolvedState = Readonly<{
  mode: ReleaseCandidate['mode'] | null
  state: LaunchState
  reason?: LaunchBlockReason
  products: readonly PublicProductProjection[]
  channels: readonly EligibleChannel[]
}>

const resolvedContexts = new WeakMap<object, ResolvedState>()

function deepFreeze<T>(value: T, seen = new WeakSet<object>()): T {
  if (typeof value !== 'object' || value === null) return value
  const objectValue = value as object
  if (seen.has(objectValue)) return value
  seen.add(objectValue)
  for (const nested of Object.values(objectValue)) deepFreeze(nested, seen)
  return Object.freeze(value)
}

function createContext(state: ResolvedState): LaunchContext {
  const frozenState = deepFreeze(state)
  const view = deepFreeze({
    mode: frozenState.mode,
    state: frozenState.state,
    ...(frozenState.reason ? { reason: frozenState.reason } : {}),
    products: frozenState.products,
  })
  resolvedContexts.set(view, frozenState)
  return view
}

function internalState(context: unknown): ResolvedState | undefined {
  if (typeof context !== 'object' || context === null) return undefined
  return resolvedContexts.get(context)
}

function blocked(reason: LaunchBlockReason): LaunchContext {
  return createContext({
    mode: null,
    state: 'BLOCKED',
    reason,
    products: [],
    channels: [],
  })
}

function canonicalJson(value: unknown): string {
  if (value === null || typeof value !== 'object') return JSON.stringify(value)
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(',')}]`
  const record = value as Record<string, unknown>
  return `{${Object.keys(record)
    .sort((left, right) => left.localeCompare(right, 'en', { sensitivity: 'variant' }))
    .map((key) => `${JSON.stringify(key)}:${canonicalJson(record[key])}`)
    .join(',')}}`
}

function sameCanonicalContent(left: unknown, right: unknown): boolean {
  return canonicalJson(left) === canonicalJson(right)
}

function homologationSnapshot(
  product: PublicProduct,
  variant: PublicProduct['variants'][number],
): HomologationPublicContent | undefined {
  if (product.composition?.state !== 'CONFIRMED' || product.allergens?.state !== 'CONFIRMED') {
    return undefined
  }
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

function isCurrentApprovedHomologation(
  product: PublicProduct,
  variant: PublicProduct['variants'][number],
  candidate: ReleaseCandidate,
  authorization: NonNullable<TrustedAuthorizationSnapshot['content']>,
): boolean {
  const publicContent = homologationSnapshot(product, variant)
  if (!publicContent) return false
  return authorization.homologations.some(
    (evidence) =>
      evidence.state === 'APPROVED' &&
      evidence.releaseId === candidate.id &&
      evidence.releaseVersion === candidate.version &&
      evidence.sku === variant.sku &&
      evidence.productId === product.id &&
      evidence.nominalVolumeMl === variant.nominalVolumeMl &&
      sameCanonicalContent(evidence.publicContent, publicContent),
  )
}

function hasApprovedOperationalGates(
  candidate: ReleaseCandidate,
  authorization: NonNullable<TrustedAuthorizationSnapshot['operations']>,
): boolean {
  return (
    authorization.state === 'APPROVED' &&
    authorization.releaseId === candidate.id &&
    authorization.releaseVersion === candidate.version &&
    Object.values(authorization.gates).every(
      (gate) =>
        gate.state === 'APPROVED' &&
        gate.releaseId === candidate.id &&
        gate.releaseVersion === candidate.version,
    )
  )
}

function materializeEligibleChannels(
  candidate: ReleaseCandidate,
  eligibleIds: readonly EligibleChannel['id'][],
): EligibleChannel[] {
  return eligibleIds.flatMap((id) => {
    const channel = candidate.channels.find((item) => item.id === id)
    if (!channel?.destination) return []
    return [{
      id: channel.id,
      label: channel.label,
      priority: channel.priority,
      destination: channel.destination,
    }]
  })
}

function channelAction(mode: ReleaseCandidate['mode'] | null, state: LaunchState, channels: readonly EligibleChannel[]): ChannelAction {
  if (mode !== 'ACTIVE' || state !== 'ACTIVE' || channels.length === 0) {
    return { kind: 'none', channels: [] }
  }
  if (channels.length === 1) return { kind: 'direct', channel: { ...channels[0] } }
  return { kind: 'select', channels: channels.map((channel) => ({ ...channel })) }
}

function frozenAction(action: ChannelAction): ChannelAction {
  return deepFreeze(action)
}

export function resolveLaunch(
  candidateInput: unknown,
  authorizationInput: unknown,
  channelPolicyInput: unknown,
): LaunchContext {
  const parsedCandidate = ReleaseCandidateSchema.safeParse(candidateInput)
  const parsedAuthorization = TrustedAuthorizationSnapshotSchema.safeParse(authorizationInput)
  const parsedPolicy = TrustedChannelPolicySchema.safeParse(channelPolicyInput)
  if (!parsedCandidate.success || !parsedAuthorization.success || !parsedPolicy.success) {
    return blocked('invalid_configuration')
  }

  const candidate = parsedCandidate.data
  const authorization = parsedAuthorization.data
  const channelPolicy = parsedPolicy.data

  if (candidate.mode === 'PRE_LAUNCH') {
    return createContext({
      mode: candidate.mode,
      state: 'PRE_LAUNCH',
      products: [],
      channels: [],
    })
  }

  if (candidate.mode === 'PREVIEW') {
    if (candidate.contentClass !== 'SYNTHETIC') return blocked('preview_requires_synthetic_content')
    return createContext({
      mode: candidate.mode,
      state: 'PREVIEW',
      products: projectSyntheticPreviewCatalog(candidate.products, candidate.publicationAllowlist),
      channels: [],
    })
  }

  const content = authorization.content
  const operations = authorization.operations
  if (
    candidate.contentClass !== 'PUBLIC_CANDIDATE' ||
    content === null ||
    operations === null ||
    content.state !== 'APPROVED' ||
    content.releaseId !== candidate.id ||
    content.releaseVersion !== candidate.version ||
    operations.state !== 'APPROVED' ||
    !hasApprovedOperationalGates(candidate, operations)
  ) {
    return blocked('approval_missing_or_revoked')
  }

  if (!sameCanonicalContent(candidate.products, content.approvedProducts)) {
    return blocked('approved_content_mismatch')
  }

  const authorizedSkus = candidate.products.flatMap((product) =>
    product.variants
      .filter(
        (variant) =>
          variant.status === 'PUBLISHED' &&
          isCurrentApprovedHomologation(product, variant, candidate, content),
      )
      .map((variant) => variant.sku),
  )
  const authorizedAssets = content.approvedProducts.flatMap((product) => product.assets)
  const authorizedProductIds = content.approvedProducts.map((product) => product.id)
  const products = projectAuthorizedCatalog(
    candidate.products,
    authorizedProductIds,
    authorizedSkus,
    authorizedAssets,
    candidate.publicationAllowlist,
  )
  if (products.length === 0) {
    return createContext({
      mode: candidate.mode,
      state: 'BLOCKED',
      reason: 'no_eligible_product',
      products: [],
      channels: [],
    })
  }

  const eligibleChannelIds = resolveEligibleChannelIds(
    candidate.channels,
    channelPolicy,
    operations,
    candidate.id,
    candidate.version,
  )
  const channels = materializeEligibleChannels(candidate, eligibleChannelIds)
  if (channels.length === 0) {
    return createContext({
      mode: candidate.mode,
      state: 'BLOCKED',
      reason: 'no_eligible_channel',
      products: [],
      channels: [],
    })
  }

  return createContext({ mode: candidate.mode, state: 'ACTIVE', products, channels })
}

export function resolveGeneralChannelAction(context: LaunchContext): ChannelAction {
  const state = internalState(context)
  if (!state) return frozenAction({ kind: 'none', channels: [] })
  return frozenAction(channelAction(state.mode, state.state, state.channels))
}

export function resolveContextualChannelAction(
  context: LaunchContext,
  slug: string,
  selectedSku?: string,
): ContextualResolution {
  const state = internalState(context)
  if (state?.state !== 'ACTIVE' || state.mode !== 'ACTIVE') {
    return deepFreeze({ kind: 'unavailable', action: { kind: 'none', channels: [] } })
  }

  const product = findProjectedProductBySlug(state.products, slug)
  if (!product) return deepFreeze({ kind: 'not-found' })

  const selection = resolveVariantSelection(product, selectedSku)
  if (selection.kind === 'not-found') return deepFreeze({ kind: 'not-found' })
  if (selection.kind === 'selection-required') {
    return deepFreeze({ kind: 'selection-required', product, variants: selection.variants })
  }
  return deepFreeze({
    kind: 'ready',
    product,
    variant: selection.variant,
    action: frozenAction(channelAction('ACTIVE', 'ACTIVE', state.channels)),
  })
}

export function assertNonCommercialBootstrap(
  candidateInput: unknown,
  authorizationInput: unknown,
  channelPolicyInput: unknown,
): { state: 'PRE_LAUNCH'; label: string } {
  const parsedCandidate = ReleaseCandidateSchema.safeParse(candidateInput)
  const parsedAuthorization = TrustedAuthorizationSnapshotSchema.safeParse(authorizationInput)
  const parsedPolicy = TrustedChannelPolicySchema.safeParse(channelPolicyInput)
  if (!parsedCandidate.success || !parsedAuthorization.success || !parsedPolicy.success) {
    throw new Error('Bootstrap release configuration is invalid')
  }

  const candidate = parsedCandidate.data
  if (
    candidate.mode !== 'PRE_LAUNCH' ||
    candidate.contentClass !== 'EMPTY' ||
    candidate.products.length !== 0 ||
    candidate.channels.length !== 0 ||
    candidate.publicationAllowlist.entries.length !== 0 ||
    parsedAuthorization.data.content !== null ||
    parsedAuthorization.data.operations !== null ||
    parsedPolicy.data.destinations.length !== 0
  ) {
    throw new Error('Bootstrap must remain empty and non-commercial')
  }

  const context = resolveLaunch(candidate, parsedAuthorization.data, parsedPolicy.data)
  if (context.state !== 'PRE_LAUNCH' || context.products.length !== 0) {
    throw new Error('Bootstrap launch policy did not fail closed')
  }
  return { state: 'PRE_LAUNCH', label: 'Ambiente técnico' }
}
