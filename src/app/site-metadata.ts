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
  title: 'GOODZ DIGITAL — ambiente técnico',
  description:
    'Ambiente de desenvolvimento técnico. Não apresenta catálogo nem operação comercial.',
})
