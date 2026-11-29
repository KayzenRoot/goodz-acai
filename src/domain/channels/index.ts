import {
  ChannelSchema,
  OperationsAuthorizationSchema,
  TrustedChannelPolicySchema,
  type Channel,
  type LaunchMode,
  type OperationsAuthorization,
  type TrustedChannelPolicy,
} from '../contracts'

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

function compareEligibleChannels(left: EligibleChannel, right: EligibleChannel): number {
  if (left.priority !== right.priority) return left.priority - right.priority
  if (left.id < right.id) return -1
  if (left.id > right.id) return 1
  return 0
}

export function resolveEligibleChannels(
  channelsInput: readonly Channel[],
  policyInput: TrustedChannelPolicy,
  authorizationInput: OperationsAuthorization | null,
  releaseId: string,
  releaseVersion: string,
): EligibleChannel[] {
  const parsedPolicy = TrustedChannelPolicySchema.safeParse(policyInput)
  const parsedAuthorization = authorizationInput
    ? OperationsAuthorizationSchema.safeParse(authorizationInput)
    : null
  const parsedChannels = channelsInput.map((channel) => ChannelSchema.safeParse(channel))

  if (
    !parsedPolicy.success ||
    !parsedAuthorization?.success ||
    parsedAuthorization.data.state !== 'APPROVED' ||
    parsedAuthorization.data.releaseId !== releaseId ||
    parsedAuthorization.data.releaseVersion !== releaseVersion ||
    parsedChannels.some((channel) => !channel.success)
  ) {
    return []
  }

  const authorizedChannels: EligibleChannel[] = []
  for (const parsedChannel of parsedChannels) {
    if (!parsedChannel.success) continue
    const channel = parsedChannel.data
    if (!channel.enabled || !channel.destination || !channel.verificationRef) continue

    const policyEntry = parsedPolicy.data.destinations.find(
      (entry) =>
        entry.channelId === channel.id &&
        entry.destination === channel.destination &&
        entry.verificationRef === channel.verificationRef,
    )
    const releaseEntry = parsedAuthorization.data.channels.find(
      (entry) =>
        entry.channelId === channel.id &&
        entry.destination === channel.destination &&
        entry.verificationRef === channel.verificationRef &&
        entry.state === 'APPROVED',
    )
    if (!policyEntry || !releaseEntry) continue

    authorizedChannels.push({
      id: channel.id,
      label: channel.label,
      priority: channel.priority,
      destination: channel.destination,
    })
  }

  return authorizedChannels.sort(compareEligibleChannels)
}

export function resolveChannelAction(
  mode: LaunchMode,
  launchIsEligible: boolean,
  channels: readonly EligibleChannel[],
): ChannelAction {
  if (mode !== 'ACTIVE' || !launchIsEligible || channels.length === 0) {
    return { kind: 'none', channels: [] }
  }
  if (channels.length === 1) return { kind: 'direct', channel: channels[0] }
  return { kind: 'select', channels: [...channels] }
}
