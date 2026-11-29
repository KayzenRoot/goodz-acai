import publicationAllowlistJson from '../../docs/website/PUBLICATION_ALLOWLIST.json'
import {
  PublicReleaseSchema,
  PublicationAllowlistSchema,
  TrustedChannelPolicySchema,
} from '../domain/contracts'
import { assertNonCommercialBootstrap } from '../domain/launch-policy'

const parsedAllowlist = PublicationAllowlistSchema.safeParse(publicationAllowlistJson)
if (!parsedAllowlist.success) {
  throw new Error('Publication allowlist configuration is invalid')
}

const parsedRelease = PublicReleaseSchema.safeParse({
  id: 'bootstrap-release',
  version: '0.1.0',
  mode: 'PRE_LAUNCH',
  contentClass: 'EMPTY',
  products: [],
  channels: [],
  publicationAllowlist: parsedAllowlist.data,
  contentAuthorization: null,
  operationsAuthorization: null,
})
if (!parsedRelease.success) {
  throw new Error('Bootstrap release configuration is invalid')
}

const parsedChannelPolicy = TrustedChannelPolicySchema.safeParse({
  version: 1,
  destinations: [],
})
if (!parsedChannelPolicy.success) {
  throw new Error('Trusted channel policy configuration is invalid')
}

export const bootstrapRelease = parsedRelease.data
export const trustedChannelPolicy = parsedChannelPolicy.data

export function validateBootstrapRelease(): { state: 'PRE_LAUNCH'; label: string } {
  return assertNonCommercialBootstrap(bootstrapRelease, trustedChannelPolicy)
}

export const bootstrapStatus = validateBootstrapRelease()
