import { describe, expect, it } from 'vitest'
import { parseSiteMetadata } from '../src/app/site-metadata'

describe('site metadata contract', () => {
  it('accepts complete synthetic technical metadata', () => {
    expect(
      parseSiteMetadata({
        title: 'Fixture técnica',
        description: 'Conteúdo sintético para validar o contrato.',
      }),
    ).toEqual({
      title: 'Fixture técnica',
      description: 'Conteúdo sintético para validar o contrato.',
    })
  })

  it('rejects missing or blank required metadata', () => {
    expect(() =>
      parseSiteMetadata({
        title: 'Fixture técnica',
        description: '   ',
      }),
    ).toThrow()
  })

  it('rejects unsupported fields', () => {
    expect(() =>
      parseSiteMetadata({
        title: 'Fixture técnica',
        description: 'Conteúdo sintético.',
        canonical: 'https://example.invalid',
      }),
    ).toThrow()
  })
})
