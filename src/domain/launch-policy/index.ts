import {
  PublicReleaseSchema,
  TrustedChannelPolicySchema,
  type ContentAuthorization,
  type PublicRelease,
} from '../contracts'
import {
  findProjectedProductBySlug,
  projectAuthorizedCatalog,
  projectSyntheticPreviewCatalog,
  resolveVariantSelection,
  type PublicProductProjection,
  type PublicVariantProjection,
} from '../catalog'
import {
  resolveChannelAction,
  resolveEligibleChannels,
  type ChannelAction,
  type EligibleChannel,
} from '../channels'

export type LaunchState = 'PREVIEW' | 'PRE_LAUNCH' | 'ACTIVE' | 'BLOCKED'

export type LaunchBlockReason =
  | 'invalid_configuration'
  | 'preview_requires_synthetic_content'
  | 'approval_missing_or_revoked'
  | 'no_eligible_product'
  | 'no_eligible_channel'

export type LaunchContext = {
  mode: PublicRelease['mode'] | null
  state: LaunchState
  reason?: LaunchBlockReason
  products: PublicProductProjection[]
  channels: EligibleChannel[]
}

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

function matchesCurrentContentAuthorization(
  release: PublicRelease,
  authorization: ContentAuthorization | null,
): authorization is ContentAuthorization {
  return (
    authorization !== null &&
    authorization.state === 'APPROVED' &&
    authorization.releaseId === release.id &&
    authorization.releaseVersion === release.version
  )
}

export function resolveLaunch(input: unknown, channelPolicyInput: unknown): LaunchContext {
  const parsedRelease = PublicReleaseSchema.safeParse(input)
  const parsedPolicy = TrustedChannelPolicySchema.safeParse(channelPolicyInput)
  if (!parsedRelease.success || !parsedPolicy.success) {
    return {
      mode: null,
      state: 'BLOCKED',
      reason: 'invalid_configuration',
      products: [],
      channels: [],
    }
  }

  const release = parsedRelease.data
  const channelPolicy = parsedPolicy.data
  if (release.mode === 'PRE_LAUNCH') {
    return {
      mode: release.mode,
      state: 'PRE_LAUNCH',
      products: [],
      channels: [],
    }
  }

  if (release.mode === 'PREVIEW') {
    if (release.contentClass !== 'SYNTHETIC') {
      return {
        mode: release.mode,
        state: 'BLOCKED',
        reason: 'preview_requires_synthetic_content',
        products: [],
        channels: [],
      }
    }
    return {
      mode: release.mode,
      state: 'PREVIEW',
      products: projectSyntheticPreviewCatalog(release.products, release.publicationAllowlist),
      channels: [],
    }
  }

  const contentAuthorization = release.contentAuthorization
  const operationsAuthorization = release.operationsAuthorization
  if (
    release.contentClass !== 'APPROVED' ||
    !matchesCurrentContentAuthorization(release, contentAuthorization) ||
    operationsAuthorization === null ||
    operationsAuthorization.state !== 'APPROVED' ||
    operationsAuthorization.releaseId !== release.id ||
    operationsAuthorization.releaseVersion !== release.version
  ) {
    return {
      mode: release.mode,
      state: 'BLOCKED',
      reason: 'approval_missing_or_revoked',
      products: [],
      channels: [],
    }
  }

  const products = projectAuthorizedCatalog(
    release.products,
    contentAuthorization.productIds,
    contentAuthorization.skus,
    contentAuthorization.assets,
    release.publicationAllowlist,
  )
  if (products.length === 0) {
    return {
      mode: release.mode,
      state: 'BLOCKED',
      reason: 'no_eligible_product',
      products: [],
      channels: [],
    }
  }

  const channels = resolveEligibleChannels(
    release.channels,
    channelPolicy,
    operationsAuthorization,
    release.id,
    release.version,
  )
  if (channels.length === 0) {
    return {
      mode: release.mode,
      state: 'BLOCKED',
      reason: 'no_eligible_channel',
      products: [],
      channels: [],
    }
  }

  return { mode: release.mode, state: 'ACTIVE', products, channels }
}

export function resolveGeneralChannelAction(context: LaunchContext): ChannelAction {
  if (context.mode === null) return { kind: 'none', channels: [] }
  return resolveChannelAction(context.mode, context.state === 'ACTIVE', context.channels)
}

export function resolveContextualChannelAction(
  context: LaunchContext,
  slug: string,
  selectedSku?: string,
): ContextualResolution {
  if (context.state !== 'ACTIVE' || context.mode !== 'ACTIVE') {
    return { kind: 'unavailable', action: { kind: 'none', channels: [] } }
  }
  const product = findProjectedProductBySlug(context.products, slug)
  if (!product) return { kind: 'not-found' }

  const selection = resolveVariantSelection(product, selectedSku)
  if (selection.kind === 'not-found') return { kind: 'not-found' }
  if (selection.kind === 'selection-required') {
    return { kind: 'selection-required', product, variants: selection.variants }
  }
  return {
    kind: 'ready',
    product,
    variant: selection.variant,
    action: resolveChannelAction('ACTIVE', true, context.channels),
  }
}

export function assertNonCommercialBootstrap(
  releaseInput: unknown,
  channelPolicyInput: unknown,
): { state: 'PRE_LAUNCH'; label: string } {
  const parsedRelease = PublicReleaseSchema.safeParse(releaseInput)
  const parsedPolicy = TrustedChannelPolicySchema.safeParse(channelPolicyInput)
  if (!parsedRelease.success || !parsedPolicy.success) {
    throw new Error('Bootstrap release configuration is invalid')
  }

  const release = parsedRelease.data
  if (
    release.mode !== 'PRE_LAUNCH' ||
    release.contentClass !== 'EMPTY' ||
    release.products.length !== 0 ||
    release.channels.length !== 0 ||
    release.publicationAllowlist.entries.length !== 0 ||
    release.contentAuthorization !== null ||
    release.operationsAuthorization !== null ||
    parsedPolicy.data.destinations.length !== 0
  ) {
    throw new Error('Bootstrap must remain empty and non-commercial')
  }

  const context = resolveLaunch(release, parsedPolicy.data)
  if (context.state !== 'PRE_LAUNCH' || context.products.length !== 0 || context.channels.length !== 0) {
    throw new Error('Bootstrap launch policy did not fail closed')
  }
  return { state: 'PRE_LAUNCH', label: 'Ambiente técnico' }
}
