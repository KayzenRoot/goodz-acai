import { z } from 'zod'

const siteMetadataSchema = z
  .object({
    title: z.string().trim().min(1),
    description: z.string().trim().min(1),
  })
  .strict()

export type SiteMetadata = z.infer<typeof siteMetadataSchema>

export function parseSiteMetadata(input: unknown): SiteMetadata {
  return siteMetadataSchema.parse(input)
}

export const siteMetadata = parseSiteMetadata({
  title: 'GOODZ AÇAÍ — pré-lançamento',
  description:
    'Site em pré-lançamento. Informações comerciais ainda não estão disponíveis.',
})
