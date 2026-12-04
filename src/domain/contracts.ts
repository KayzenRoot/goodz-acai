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
    path: z.string().refine(isSafePublicationAssetPath),
    sha256: z.string().regex(/^[a-f0-9]{64}$/u),
  })
  .strict()
export type PublicAssetReference = z.infer<typeof PublicAssetReferenceSchema>

const PUBLICATION_METADATA_PLACEHOLDERS = new Set(['tbd', 'pending', 'unknown', 'none', 'n/a'])
const PUBLICATION_METADATA_CONTROL_CHARACTERS = /[\p{Cc}\p{Cf}]/u

const PublicationMetadataTextSchema = z
  .string()
  .min(1)
  .refine((value) => Array.from(value).length <= 512)
  .refine((value) => value.trim().length > 0)
  .refine((value) => !PUBLICATION_METADATA_PLACEHOLDERS.has(value.trim().toLowerCase()))
  .refine((value) => !PUBLICATION_METADATA_CONTROL_CHARACTERS.test(value))

const PublicationRecordSha256Schema = z.string().regex(/^[a-f0-9]{64}$/u)

const MetadataReviewReferenceSchema = z
  .object({
    reference: z
      .string()
      .regex(/^docs\/website\/DECISIONS_LEDGER\.md#asset-metadata-review-[a-z0-9]+(?:-[a-z0-9]+)*$/u),
    sha256: PublicationRecordSha256Schema,
  })
  .strict()

const PublicationAuthorizationReferenceSchema = z
  .object({
    reference: z
      .string()
      .regex(/^docs\/website\/DECISIONS_LEDGER\.md#asset-publication-authorization-[a-z0-9]+(?:-[a-z0-9]+)*$/u),
    sha256: PublicationRecordSha256Schema,
  })
  .strict()

function isSafePublicationAssetPath(path: string): boolean {
  if (
    path.startsWith('/') ||
    path.includes('\\') ||
    path.includes(':') ||
    path.includes('\0') ||
    path.normalize('NFC') !== path ||
    PUBLICATION_METADATA_CONTROL_CHARACTERS.test(path)
  ) {
    return false
  }

  const segments = path.split('/')
  if (
    segments.length < 2 ||
    segments[0] !== 'public' ||
    segments.some(
      (segment) =>
        segment.length === 0 ||
        segment === '.' ||
        segment === '..' ||
        segment.endsWith('.') ||
        segment.endsWith(' '),
    )
  ) {
    return false
  }

  const reservedWindowsName = /^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])$/iu
  if (segments.some((segment) => reservedWindowsName.test(segment.split('.', 1)[0] ?? ''))) {
    return false
  }

  const filename = segments[segments.length - 1] ?? ''
  return (
    !filename.startsWith('.') &&
    filename.split('.').length === 2 &&
    filename.slice(filename.lastIndexOf('.') + 1).toLowerCase() === 'svg'
  )
}

export const PublicationAllowlistEntrySchema = z
  .object({
    path: PublicAssetReferenceSchema.shape.path,
    type: z.literal('image/svg+xml'),
    size_bytes: z.number().int().positive().max(256_000),
    sha256: PublicationRecordSha256Schema,
    origin: PublicationMetadataTextSchema,
    license: PublicationMetadataTextSchema,
    purpose: PublicationMetadataTextSchema,
    metadata_review: MetadataReviewReferenceSchema,
    authorization: PublicationAuthorizationReferenceSchema,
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

export const InstitutionalAssetManifestSchema = z
  .object({
    schema_version: z.literal(1),
    entries: z
      .array(
        z
          .object({
            path: z.string().regex(/^public\/(?:brand\/(?:goodz-wordmark\.svg|[a-z0-9][a-z0-9-]{0,63}\.webp)|fonts\/(?:OFL\.txt|LatoLatin-(?:Regular|Bold|Black|BlackItalic)\.woff2))$/u),
            type: z.enum(['image/webp', 'image/svg+xml', 'font/woff2', 'text/plain']),
            size_bytes: z.number().int().positive().max(750_000),
            sha256: PublicationRecordSha256Schema,
            origin: PublicationMetadataTextSchema,
            license: PublicationMetadataTextSchema,
            metadata_review: MetadataReviewReferenceSchema,
            purpose: PublicationMetadataTextSchema,
            authorization: PublicationAuthorizationReferenceSchema,
          })
          .strict()
          .refine(({ path, type, size_bytes }) => {
            if (path.endsWith('.svg')) return type === 'image/svg+xml' && size_bytes <= 256_000
            if (path.endsWith('.woff2')) return type === 'font/woff2' && size_bytes <= 64_000
            if (path.endsWith('.txt')) return type === 'text/plain' && size_bytes <= 64_000
            return type === 'image/webp'
          }),
      )
      .max(32),
  })
  .strict()
  .superRefine((manifest, context) => {
    const paths = new Set<string>()
    const hashes = new Set<string>()
    for (const [index, entry] of manifest.entries.entries()) {
      if (paths.has(entry.path) || hashes.has(entry.sha256)) {
        context.addIssue({
          code: 'custom',
          path: ['entries', index],
          message: 'duplicate institutional asset',
        })
      }
      paths.add(entry.path)
      hashes.add(entry.sha256)
    }
  })

const NominalVolumeSchema = z.union([
  z.literal(300),
  z.literal(500),
  z.literal(700),
  z.literal(1000),
])
export type NominalVolume = z.infer<typeof NominalVolumeSchema>

export const PublicVariantSchema = z
  .object({
    sku: StableIdSchema,
    productId: StableIdSchema,
    nominalVolumeMl: NominalVolumeSchema,
    status: PublicationStatusSchema,
  })
  .strict()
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

const ReleaseVersionSchema = z.string().regex(/^\d+\.\d+\.\d+(?:-[A-Za-z0-9.-]+)?$/u)

const ConfirmedContentSchema = z
  .object({ state: z.literal('CONFIRMED'), items: z.array(PublicTextSchema).max(80) })
  .strict()

export const HomologationPublicContentSchema = z
  .object({
    product: z
      .object({
        id: StableIdSchema,
        slug: SlugSchema,
        category: ProductCategorySchema,
        name: PublicTextSchema,
        description: PublicTextSchema,
        composition: ConfirmedContentSchema,
        allergens: ConfirmedContentSchema,
        assets: z.array(PublicAssetReferenceSchema).max(64),
      })
      .strict(),
    variant: z
      .object({
        productId: StableIdSchema,
        sku: StableIdSchema,
        nominalVolumeMl: NominalVolumeSchema,
      })
      .strict(),
  })
  .strict()
export type HomologationPublicContent = z.infer<typeof HomologationPublicContentSchema>

export const HomologationEvidenceSchema = z
  .object({
    state: EvidenceStatusSchema,
    releaseId: StableIdSchema,
    releaseVersion: ReleaseVersionSchema,
    sku: StableIdSchema,
    productId: StableIdSchema,
    nominalVolumeMl: NominalVolumeSchema,
    publicContent: HomologationPublicContentSchema,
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
    if (
      evidence.productId !== evidence.publicContent.product.id ||
      evidence.productId !== evidence.publicContent.variant.productId ||
      evidence.sku !== evidence.publicContent.variant.sku ||
      evidence.nominalVolumeMl !== evidence.publicContent.variant.nominalVolumeMl
    ) {
      context.addIssue({
        code: 'custom',
        path: ['publicContent'],
        message: 'homologation scope must match its exact public content',
      })
    }
  })

export const ContentAuthorizationSchema = z
  .object({
    state: z.enum(['APPROVED', 'REVOKED']),
    releaseId: StableIdSchema,
    releaseVersion: ReleaseVersionSchema,
    approvedProducts: CatalogSchema,
    homologations: z.array(HomologationEvidenceSchema).max(2000),
    reference: ReferenceSchema,
  })
  .strict()
  .superRefine((authorization, context) => {
    const skus = new Set<string>()
    authorization.homologations.forEach((evidence, index) => {
      const sku = normalizeStableId(evidence.sku)
      if (skus.has(sku)) {
        context.addIssue({
          code: 'custom',
          path: ['homologations', index, 'sku'],
          message: 'duplicate homologation SKU',
        })
      }
      skus.add(sku)
    })
  })
export type ContentAuthorization = z.infer<typeof ContentAuthorizationSchema>

export const ApprovalRecordSchema = z
  .object({
    state: EvidenceStatusSchema,
    releaseId: StableIdSchema,
    releaseVersion: ReleaseVersionSchema,
    reference: ReferenceSchema.optional(),
  })
  .strict()
  .superRefine((approval, context) => {
    if (approval.state !== 'PENDING' && approval.reference === undefined) {
      context.addIssue({
        code: 'custom',
        path: ['reference'],
        message: 'approved and revoked gate evidence requires a reference',
      })
    }
  })

export const CommercialOperationalGatesSchema = z
  .object({
    productIdentification: ApprovalRecordSchema,
    publicContent: ApprovalRecordSchema,
    photosAndLicenses: ApprovalRecordSchema,
    volumes: ApprovalRecordSchema,
    allergens: ApprovalRecordSchema,
    commercialTerms: ApprovalRecordSchema,
    operations: ApprovalRecordSchema,
    deliveryConditions: ApprovalRecordSchema,
    serviceConditions: ApprovalRecordSchema,
    regularization: ApprovalRecordSchema,
    channelOwnership: ApprovalRecordSchema,
    ownerAuthorization: ApprovalRecordSchema,
    releaseAcceptance: ApprovalRecordSchema,
    releaseSmoke: ApprovalRecordSchema,
  })
  .strict()
export type CommercialOperationalGates = z.infer<typeof CommercialOperationalGatesSchema>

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
    releaseVersion: ReleaseVersionSchema,
    gates: CommercialOperationalGatesSchema,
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

export const TrustedAuthorizationSnapshotSchema = z
  .object({
    content: ContentAuthorizationSchema.nullable(),
    operations: OperationsAuthorizationSchema.nullable(),
  })
  .strict()
export type TrustedAuthorizationSnapshot = z.infer<typeof TrustedAuthorizationSnapshotSchema>

export const ReleaseCandidateSchema = z
  .object({
    id: StableIdSchema,
    version: ReleaseVersionSchema,
    mode: LaunchModeSchema,
    contentClass: z.enum(['EMPTY', 'SYNTHETIC', 'PUBLIC_CANDIDATE']),
    products: CatalogSchema,
    channels: z.array(ChannelSchema).max(3),
    publicationAllowlist: PublicationAllowlistSchema,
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
export type ReleaseCandidate = z.infer<typeof ReleaseCandidateSchema>
