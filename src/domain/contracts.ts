import { z } from 'zod'

const CONTROL_CHARACTERS = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F-\u009F\u202A-\u202E\u2066-\u2069]/u

export const StableIdSchema = z
  .string()
  .min(2)
  .max(80)
  .regex(/^[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*$/u)

export const ReferenceSchema = z
  .string()
  .min(2)
  .max(160)
  .regex(/^[A-Za-z0-9][A-Za-z0-9._:/#-]*$/u)

export const PublicTextSchema = z
  .string()
  .min(1)
  .max(2000)
  .refine((value) => value === value.trim() && !CONTROL_CHARACTERS.test(value))

export const LaunchModeSchema = z.enum(['PREVIEW', 'PRE_LAUNCH', 'ACTIVE'])
export type LaunchMode = z.infer<typeof LaunchModeSchema>

export const PublicationStatusSchema = z.enum(['DRAFT', 'PUBLISHED', 'REVOKED'])
export type PublicationStatus = z.infer<typeof PublicationStatusSchema>

export const EvidenceStatusSchema = z.enum(['PENDING', 'APPROVED', 'REVOKED'])

export const ProductCategorySchema = z.enum([
  'AUTHORIAL',
  'PURE',
  'MY_WAY',
  'TOGETHER',
])
export type ProductCategory = z.infer<typeof ProductCategorySchema>

export function normalizeStableId(value: string): string {
  return value.normalize('NFKC').toLowerCase()
}

export function normalizeSlug(value: string): string {
  return value
    .normalize('NFKD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .trim()
    .replace(/[\s_]+/gu, '-')
    .replace(/-+/gu, '-')
    .replace(/^-|-$/gu, '')
}

const SlugSchema = z
  .string()
  .min(1)
  .max(120)
  .regex(/^[\p{Script=Latin}\p{M}\p{N} _-]+$/u)
  .refine((value) => /^[a-z0-9]+(?:-[a-z0-9]+)*$/u.test(normalizeSlug(value)))

const ConfirmationSchema = z.discriminatedUnion('state', [
  z.object({ state: z.literal('UNKNOWN') }).strict(),
  z
    .object({
      state: z.literal('CONFIRMED'),
      items: z.array(PublicTextSchema).max(80),
    })
    .strict(),
])

export const PublicAssetReferenceSchema = z
  .object({
    path: z.string().regex(/^public\/(?:[a-z0-9][a-z0-9._-]*\/)*[a-z0-9][a-z0-9._-]*\.svg$/u),
    sha256: z.string().regex(/^[a-f0-9]{64}$/u),
  })
  .strict()
export type PublicAssetReference = z.infer<typeof PublicAssetReferenceSchema>

export const PublicationAllowlistEntrySchema = z
  .object({
    path: PublicAssetReferenceSchema.shape.path,
    type: z.literal('image/svg+xml'),
    size_bytes: z.number().int().positive().max(256_000),
    sha256: z.string().regex(/^[a-f0-9]{64}$/u),
    origin: ReferenceSchema,
    license: ReferenceSchema,
    purpose: PublicTextSchema,
    metadata_review: ReferenceSchema,
    authorization: ReferenceSchema,
  })
  .strict()
export type PublicationAllowlistEntry = z.infer<typeof PublicationAllowlistEntrySchema>

export const PublicationAllowlistSchema = z
  .object({
    version: z.literal(1),
    entries: z.array(PublicationAllowlistEntrySchema).max(256),
  })
  .strict()
  .superRefine((allowlist, context) => {
    const paths = new Set<string>()
    const hashes = new Set<string>()
    for (const [index, entry] of allowlist.entries.entries()) {
      if (paths.has(entry.path) || hashes.has(entry.sha256)) {
        context.addIssue({
          code: 'custom',
          path: ['entries', index],
          message: 'duplicate allowlist asset',
        })
      }
      paths.add(entry.path)
      hashes.add(entry.sha256)
    }
  })
export type PublicationAllowlist = z.infer<typeof PublicationAllowlistSchema>

const NominalVolumeSchema = z.union([
  z.literal(300),
  z.literal(500),
  z.literal(700),
  z.literal(1000),
])

export const HomologationEvidenceSchema = z
  .object({
    state: EvidenceStatusSchema,
    sku: StableIdSchema,
    productId: StableIdSchema,
    nominalVolumeMl: NominalVolumeSchema,
    reference: ReferenceSchema.optional(),
  })
  .strict()
  .superRefine((evidence, context) => {
    if (evidence.state !== 'PENDING' && evidence.reference === undefined) {
      context.addIssue({
        code: 'custom',
        path: ['reference'],
        message: 'approved and revoked evidence requires a reference',
      })
    }
  })

export const PublicVariantSchema = z
  .object({
    sku: StableIdSchema,
    productId: StableIdSchema,
    nominalVolumeMl: NominalVolumeSchema,
    status: PublicationStatusSchema,
    homologation: HomologationEvidenceSchema,
  })
  .strict()
  .superRefine((variant, context) => {
    if (
      variant.homologation.sku !== variant.sku ||
      variant.homologation.productId !== variant.productId ||
      variant.homologation.nominalVolumeMl !== variant.nominalVolumeMl
    ) {
      context.addIssue({
        code: 'custom',
        path: ['homologation'],
        message: 'homologation scope does not match variant',
      })
    }
    if (variant.status === 'PUBLISHED' && variant.homologation.state !== 'APPROVED') {
      context.addIssue({
        code: 'custom',
        path: ['homologation', 'state'],
        message: 'published variants require approved homologation',
      })
    }
    if (variant.status === 'REVOKED' && variant.homologation.state !== 'REVOKED') {
      context.addIssue({
        code: 'custom',
        path: ['homologation', 'state'],
        message: 'revoked variants require revoked homologation',
      })
    }
  })
export type PublicVariant = z.infer<typeof PublicVariantSchema>

export const PublicProductSchema = z
  .object({
    id: StableIdSchema,
    slug: SlugSchema,
    category: ProductCategorySchema,
    name: PublicTextSchema,
    description: PublicTextSchema,
    status: PublicationStatusSchema,
    composition: ConfirmationSchema.optional(),
    allergens: ConfirmationSchema.optional(),
    assets: z.array(PublicAssetReferenceSchema).max(64),
    variants: z.array(PublicVariantSchema).max(256),
  })
  .strict()
  .superRefine((product, context) => {
    const assetPaths = new Set<string>()
    for (const [index, asset] of product.assets.entries()) {
      if (assetPaths.has(asset.path)) {
        context.addIssue({
          code: 'custom',
          path: ['assets', index, 'path'],
          message: 'duplicate product asset',
        })
      }
      assetPaths.add(asset.path)
    }
    if (product.status === 'PUBLISHED') {
      for (const field of ['composition', 'allergens'] as const) {
        if (product[field]?.state !== 'CONFIRMED') {
          context.addIssue({
            code: 'custom',
            path: [field],
            message: 'published products require confirmed public content',
          })
        }
      }
    }
  })
export type PublicProduct = z.infer<typeof PublicProductSchema>

export const CatalogSchema = z.array(PublicProductSchema).max(500).superRefine((products, context) => {
  const productIds = new Set<string>()
  const slugs = new Set<string>()
  const skus = new Set<string>()

  for (const [productIndex, product] of products.entries()) {
    const productId = normalizeStableId(product.id)
    const slug = normalizeSlug(product.slug)
    if (productIds.has(productId)) {
      context.addIssue({
        code: 'custom',
        path: [productIndex, 'id'],
        message: 'duplicate or normalization-colliding product id',
      })
    }
    if (slugs.has(slug)) {
      context.addIssue({
        code: 'custom',
        path: [productIndex, 'slug'],
        message: 'duplicate or normalization-colliding product slug',
      })
    }
    productIds.add(productId)
    slugs.add(slug)

    for (const [variantIndex, variant] of product.variants.entries()) {
      const sku = normalizeStableId(variant.sku)
      if (variant.productId !== product.id) {
        context.addIssue({
          code: 'custom',
          path: [productIndex, 'variants', variantIndex, 'productId'],
          message: 'variant product relation is invalid',
        })
      }
      if (skus.has(sku)) {
        context.addIssue({
          code: 'custom',
          path: [productIndex, 'variants', variantIndex, 'sku'],
          message: 'duplicate or normalization-colliding SKU',
        })
      }
      skus.add(sku)
    }
  }
})

export const ChannelIdSchema = z.enum(['whatsapp', 'ifood', '99food'])
export type ChannelId = z.infer<typeof ChannelIdSchema>

const DOMAIN_NAME = /^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/u
const SAFE_PATH = /^\/(?:[A-Za-z0-9._~-]+(?:\/[A-Za-z0-9._~-]+)*)?\/?$/u

export function isCanonicalHttpsDestination(value: string): boolean {
  if (
    value !== value.trim() ||
    !value.startsWith('https://') ||
    /[\p{Cc}\p{Cf}\\%?#]/u.test(value)
  ) {
    return false
  }

  try {
    const parsed = new URL(value)
    const hostname = parsed.hostname
    const pathSegments = parsed.pathname.split('/')
    return (
      parsed.protocol === 'https:' &&
      parsed.href === value &&
      parsed.username === '' &&
      parsed.password === '' &&
      parsed.port === '' &&
      parsed.search === '' &&
      parsed.hash === '' &&
      DOMAIN_NAME.test(hostname) &&
      !/^(?:\d{1,3}\.){3}\d{1,3}$/u.test(hostname) &&
      !hostname.endsWith('.') &&
      !hostname.endsWith('.localhost') &&
      !hostname.endsWith('.local') &&
      SAFE_PATH.test(parsed.pathname) &&
      !pathSegments.some((segment) => segment === '.' || segment === '..')
    )
  } catch {
    return false
  }
}

export const HttpsDestinationSchema = z
  .string()
  .min(1)
  .max(2048)
  .refine(isCanonicalHttpsDestination, 'destination must be canonical HTTPS')

export const ChannelSchema = z
  .object({
    id: ChannelIdSchema,
    label: PublicTextSchema,
    enabled: z.boolean(),
    priority: z.number().finite().int().min(0).max(10_000),
    destination: HttpsDestinationSchema.optional(),
    verificationRef: ReferenceSchema.optional(),
  })
  .strict()
  .superRefine((channel, context) => {
    if (channel.enabled && (!channel.destination || !channel.verificationRef)) {
      context.addIssue({
        code: 'custom',
        message: 'enabled channels require a destination and verification reference',
      })
    }
    if (Boolean(channel.destination) !== Boolean(channel.verificationRef)) {
      context.addIssue({
        code: 'custom',
        message: 'channel destination and verification reference must be paired',
      })
    }
  })
export type Channel = z.infer<typeof ChannelSchema>

export const TrustedChannelDestinationSchema = z
  .object({
    channelId: ChannelIdSchema,
    destination: HttpsDestinationSchema,
    verificationRef: ReferenceSchema,
  })
  .strict()

export const TrustedChannelPolicySchema = z
  .object({
    version: z.literal(1),
    destinations: z.array(TrustedChannelDestinationSchema).max(3),
  })
  .strict()
  .superRefine((policy, context) => {
    const channelIds = new Set<string>()
    for (const [index, entry] of policy.destinations.entries()) {
      if (channelIds.has(entry.channelId)) {
        context.addIssue({
          code: 'custom',
          path: ['destinations', index, 'channelId'],
          message: 'duplicate trusted channel destination',
        })
      }
      channelIds.add(entry.channelId)
    }
  })
export type TrustedChannelPolicy = z.infer<typeof TrustedChannelPolicySchema>

export const ContentAuthorizationSchema = z
  .object({
    state: z.enum(['APPROVED', 'REVOKED']),
    releaseId: StableIdSchema,
    releaseVersion: z.string().regex(/^\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?$/u),
    productIds: z.array(StableIdSchema).max(500),
    skus: z.array(StableIdSchema).max(2000),
    assets: z.array(PublicAssetReferenceSchema).max(256),
    reference: ReferenceSchema,
  })
  .strict()
  .superRefine((authorization, context) => {
    const uniqueIds = (values: string[], field: 'productIds' | 'skus') => {
      const seen = new Set<string>()
      values.forEach((value, index) => {
        const normalized = normalizeStableId(value)
        if (seen.has(normalized)) {
          context.addIssue({
            code: 'custom',
            path: [field, index],
            message: 'duplicate authorization scope id',
          })
        }
        seen.add(normalized)
      })
    }
    uniqueIds(authorization.productIds, 'productIds')
    uniqueIds(authorization.skus, 'skus')
    const assets = new Set<string>()
    authorization.assets.forEach((asset, index) => {
      if (assets.has(asset.path)) {
        context.addIssue({
          code: 'custom',
          path: ['assets', index, 'path'],
          message: 'duplicate authorized asset',
        })
      }
      assets.add(asset.path)
    })
  })
export type ContentAuthorization = z.infer<typeof ContentAuthorizationSchema>

export const OperationsChannelAuthorizationSchema = z
  .object({
    state: EvidenceStatusSchema,
    channelId: ChannelIdSchema,
    destination: HttpsDestinationSchema,
    verificationRef: ReferenceSchema,
    reference: ReferenceSchema.optional(),
  })
  .strict()
  .superRefine((authorization, context) => {
    if (authorization.state !== 'PENDING' && authorization.reference === undefined) {
      context.addIssue({
        code: 'custom',
        path: ['reference'],
        message: 'approved and revoked channel evidence requires a reference',
      })
    }
  })

export const OperationsAuthorizationSchema = z
  .object({
    state: z.enum(['APPROVED', 'REVOKED']),
    releaseId: StableIdSchema,
    releaseVersion: z.string().regex(/^\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?$/u),
    channels: z.array(OperationsChannelAuthorizationSchema).max(3),
    reference: ReferenceSchema,
  })
  .strict()
  .superRefine((authorization, context) => {
    const channelIds = new Set<string>()
    for (const [index, entry] of authorization.channels.entries()) {
      if (channelIds.has(entry.channelId)) {
        context.addIssue({
          code: 'custom',
          path: ['channels', index, 'channelId'],
          message: 'duplicate authorized channel',
        })
      }
      channelIds.add(entry.channelId)
    }
  })
export type OperationsAuthorization = z.infer<typeof OperationsAuthorizationSchema>

export const PublicReleaseSchema = z
  .object({
    id: StableIdSchema,
    version: z.string().regex(/^\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?$/u),
    mode: LaunchModeSchema,
    contentClass: z.enum(['EMPTY', 'SYNTHETIC', 'APPROVED']),
    products: CatalogSchema,
    channels: z.array(ChannelSchema).max(3),
    publicationAllowlist: PublicationAllowlistSchema,
    contentAuthorization: ContentAuthorizationSchema.nullable(),
    operationsAuthorization: OperationsAuthorizationSchema.nullable(),
  })
  .strict()
  .superRefine((release, context) => {
    const channelIds = new Set<string>()
    const destinations = new Set<string>()
    release.channels.forEach((channel, index) => {
      if (channelIds.has(channel.id) || (channel.destination && destinations.has(channel.destination))) {
        context.addIssue({
          code: 'custom',
          path: ['channels', index],
          message: 'duplicate channel id or destination',
        })
      }
      channelIds.add(channel.id)
      if (channel.destination) destinations.add(channel.destination)
    })
  })
export type PublicRelease = z.infer<typeof PublicReleaseSchema>
