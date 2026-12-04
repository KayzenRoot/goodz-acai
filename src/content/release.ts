import institutionalAssetManifestJson from '../../docs/website/INSTITUTIONAL_ASSET_MANIFEST.json'
import publicationAllowlistJson from '../../docs/website/PUBLICATION_ALLOWLIST.json'
import {
  InstitutionalAssetManifestSchema,
  PublicationAllowlistSchema,
  ReleaseCandidateSchema,
  TrustedAuthorizationSnapshotSchema,
  TrustedChannelPolicySchema,
} from '../domain/contracts'
import { trustedAuthorizationSnapshotInput } from './authorization-snapshot'
import { assertNonCommercialBootstrap } from '../domain/launch-policy'

function freezeConfiguration<T>(value: T, seen = new WeakSet<object>()): T {
  if (typeof value !== 'object' || value === null) return value
  const record = value as object
  if (seen.has(record)) return value
  seen.add(record)
  for (const nested of Object.values(record)) freezeConfiguration(nested, seen)
  return Object.freeze(value)
}

const parsedAllowlist = PublicationAllowlistSchema.safeParse(publicationAllowlistJson)
if (!parsedAllowlist.success) {
  throw new Error('Publication allowlist configuration is invalid')
}

const parsedRelease = ReleaseCandidateSchema.safeParse({
  id: 'bootstrap-release',
  version: '0.1.0',
  mode: 'PRE_LAUNCH',
  contentClass: 'EMPTY',
  products: [],
  channels: [],
  publicationAllowlist: parsedAllowlist.data,
})
if (!parsedRelease.success) {
  throw new Error('Bootstrap release configuration is invalid')
}

const parsedChannelPolicy = TrustedChannelPolicySchema.safeParse({
  version: 1,
  destinations: [],
})
const parsedAuthorizationSnapshot = TrustedAuthorizationSnapshotSchema.safeParse(
  trustedAuthorizationSnapshotInput,
)
if (!parsedChannelPolicy.success || !parsedAuthorizationSnapshot.success) {
  throw new Error('Trusted channel policy configuration is invalid')
}

export const bootstrapRelease = freezeConfiguration(parsedRelease.data)
export const trustedChannelPolicy = freezeConfiguration(parsedChannelPolicy.data)
export const trustedAuthorizationSnapshot = freezeConfiguration(parsedAuthorizationSnapshot.data)

const parsedInstitutionalAssets = InstitutionalAssetManifestSchema.safeParse(institutionalAssetManifestJson)
if (!parsedInstitutionalAssets.success) {
  throw new Error('Institutional asset manifest is invalid or unsupported')
}

export const bootstrapWordmarkUrl = parsedInstitutionalAssets.data.entries.some(
  ({ path, type }) => path === 'public/brand/goodz-wordmark.svg' && type === 'image/svg+xml',
) ? '/brand/goodz-wordmark.svg' : null

export function validateBootstrapRelease(): { state: 'PRE_LAUNCH'; label: string } {
  return assertNonCommercialBootstrap(
    bootstrapRelease,
    trustedAuthorizationSnapshot,
    trustedChannelPolicy,
  )
}

export const bootstrapStatus = validateBootstrapRelease()
