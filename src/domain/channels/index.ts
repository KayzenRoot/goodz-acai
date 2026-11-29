import {
  ChannelSchema,
  OperationsAuthorizationSchema,
  TrustedChannelPolicySchema,
  type Channel,
  type ChannelId,
  type OperationsAuthorization,
  type TrustedChannelPolicy,
} from '../contracts'

/** Channel data returned by the authorized launch-policy resolver. */
export type EligibleChannel = {
  id: Channel['id']
  label: string
  priority: number
  destination: string
}

export type ChannelAction =
  | { kind: 'none'; channels: [] }
  | { kind: 'direct'; channel: EligibleChannel }
  | { kind: 'select'; channels: EligibleChannel[] }

/**
 * Pure authorization match used by launch-policy. Only channel IDs leave this
 * module; destinations are retained by the opaque launch resolver.
 */
export function resolveEligibleChannelIds(
  channelsInput: readonly Channel[],
  policyInput: TrustedChannelPolicy,
  authorizationInput: OperationsAuthorization,
  releaseId: string,
  releaseVersion: string,
): ChannelId[] {
  if (!Array.isArray(channelsInput) || channelsInput.length > 3) return []
  const policy = TrustedChannelPolicySchema.safeParse(policyInput)
  const authorization = OperationsAuthorizationSchema.safeParse(authorizationInput)
  const parsedChannels = channelsInput.map((channel) => ChannelSchema.safeParse(channel))
  if (
    !policy.success ||
    !authorization.success ||
    authorization.data.state !== 'APPROVED' ||
    authorization.data.releaseId !== releaseId ||
    authorization.data.releaseVersion !== releaseVersion ||
    Object.values(authorization.data.gates).some(
      (gate) =>
        gate.state !== 'APPROVED' ||
        gate.releaseId !== releaseId ||
        gate.releaseVersion !== releaseVersion,
    ) ||
    parsedChannels.some((channel) => !channel.success)
  ) {
    return []
  }

  const channels = parsedChannels.flatMap((result) => (result.success ? [result.data] : []))
  const channelIds = new Set(channels.map((channel) => channel.id))
  if (channelIds.size !== channels.length) return []

  return channels
    .filter((channel) => {
      if (!channel.enabled || !channel.destination || !channel.verificationRef) return false
      const destination = policy.data.destinations.some(
        (entry) =>
          entry.channelId === channel.id &&
          entry.destination === channel.destination &&
          entry.verificationRef === channel.verificationRef,
      )
      const approvedChannel = authorization.data.channels.some(
        (entry) =>
          entry.state === 'APPROVED' &&
          entry.channelId === channel.id &&
          entry.destination === channel.destination &&
          entry.verificationRef === channel.verificationRef,
      )
      return destination && approvedChannel
    })
    .sort((left, right) => {
      if (left.priority !== right.priority) return left.priority - right.priority
      if (left.id < right.id) return -1
      if (left.id > right.id) return 1
      return 0
    })
    .map((channel) => channel.id)
}
