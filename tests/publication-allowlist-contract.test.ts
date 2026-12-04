import { createHash } from 'node:crypto'
import { spawnSync } from 'node:child_process'
import { describe, expect, it } from 'vitest'
import { InstitutionalAssetManifestSchema, PublicationAllowlistSchema } from '../src/domain/contracts'
import { resolveLaunch } from '../src/domain/launch-policy'
import {
  createRelease,
  createSyntheticProduct,
  createTrustedAuthorizationSnapshot,
  createTrustedChannelPolicy,
} from './domain-fixtures'

type SyntheticReference = { reference: string; sha256: string }

type SyntheticEntry = {
  path: string
  type: 'image/svg+xml'
  size_bytes: number
  sha256: string
  origin: string
  license: string
  purpose: string
  metadata_review: SyntheticReference
  authorization: SyntheticReference
  [key: string]: unknown
}

type SyntheticFixture = {
  entry: SyntheticEntry
  manifest: { version: 1; entries: SyntheticEntry[] }
  files: Array<{ path: string; bytes: Buffer }>
  publicPaths: string[]
}

type GuardResult = { valid: boolean; errors: string[] }

function sha256(data: Buffer | string): string {
  return createHash('sha256').update(data).digest('hex')
}

function createSyntheticFixture(
  assetPath = 'public/icons/synthetic-approval.svg',
): SyntheticFixture {
  const assetBytes = Buffer.from(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="M2 2 L22 22" fill="none" stroke="#450B65"/></svg>',
    'utf8',
  )
  const assetHash = sha256(assetBytes)
  const metadataAnchor = 'asset-metadata-review-synthetic-001'
  const authorizationAnchor = 'asset-publication-authorization-synthetic-001'
  const metadataRecord = {
    schema_version: 1,
    record_type: 'metadata_review',
    record_id: 'synthetic-001',
    asset_path: assetPath,
    asset_sha256: assetHash,
    status: 'REVIEWED',
  }
  const authorizationRecord = {
    schema_version: 1,
    record_type: 'publication_authorization',
    record_id: 'synthetic-001',
    asset_path: assetPath,
    asset_sha256: assetHash,
    status: 'APPROVED',
  }
  const fence = String.fromCharCode(96).repeat(3)
  const ledgerBytes = Buffer.from(
    [
      '# Synthetic publication test records',
      '',
      '## ' + metadataAnchor,
      fence + 'json',
      JSON.stringify(metadataRecord),
      fence,
      '',
      '## ' + authorizationAnchor,
      fence + 'json',
      JSON.stringify(authorizationRecord),
      fence,
      '',
    ].join('\n'),
    'utf8',
  )
  const ledgerHash = sha256(ledgerBytes)
  const entry: SyntheticEntry = {
    path: assetPath,
    type: 'image/svg+xml',
    size_bytes: assetBytes.length,
    sha256: assetHash,
    origin: 'Synthetic source created in tests',
    license: 'CC0-1.0 synthetic test fixture',
    purpose: 'Check publication allowlist contract only',
    metadata_review: {
      reference:
        'docs/website/DECISIONS_LEDGER.md#' + metadataAnchor,
      sha256: ledgerHash,
    },
    authorization: {
      reference:
        'docs/website/DECISIONS_LEDGER.md#' + authorizationAnchor,
      sha256: ledgerHash,
    },
  }

  return {
    entry,
    manifest: { version: 1, entries: [entry] },
    files: [
      { path: assetPath, bytes: assetBytes },
      { path: 'docs/website/DECISIONS_LEDGER.md', bytes: ledgerBytes },
    ],
    publicPaths: [assetPath],
  }
}

function validateWithPythonGuard(fixture: SyntheticFixture): GuardResult {
  const result = spawnSync(
    'python',
    ['tests/validate_publication_allowlist_contract.py'],
    {
      cwd: process.cwd(),
      input: JSON.stringify({
        manifest: fixture.manifest,
        files: fixture.files.map(({ path, bytes }) => ({
          path,
          base64: bytes.toString('base64'),
        })),
        public_paths: fixture.publicPaths,
      }),
      encoding: 'utf8',
      maxBuffer: 1_000_000,
    },
  )
  if (result.error || result.status !== 0) {
    throw new Error('canonical Publication Guard fixture check failed')
  }

  const parsed: unknown = JSON.parse(result.stdout)
  if (
    typeof parsed !== 'object' ||
    parsed === null ||
    !('valid' in parsed) ||
    typeof parsed.valid !== 'boolean' ||
    !('errors' in parsed) ||
    !Array.isArray(parsed.errors)
  ) {
    throw new Error('canonical Publication Guard returned an invalid fixture summary')
  }
  return parsed as GuardResult
}

describe('PublicationAllowlistSchema compatibility with the Python Publication Guard', () => {
  it('accepts canonical references and projects only the exact approved asset', () => {
    const fixture = createSyntheticFixture()
    expect(PublicationAllowlistSchema.safeParse(fixture.manifest).success).toBe(true)
    expect(validateWithPythonGuard(fixture)).toEqual({ valid: true, errors: [] })

    const release = createRelease('ACTIVE', 1)
    const products = release.products as Array<Record<string, unknown>>
    products[0].assets = [{ path: fixture.entry.path, sha256: fixture.entry.sha256 }]
    Reflect.set(release, 'publicationAllowlist', fixture.manifest)
    const approvedProduct = structuredClone(products[0]) as ReturnType<typeof createSyntheticProduct>
    const authorization = createTrustedAuthorizationSnapshot({
      approvedProducts: [approvedProduct],
    })
    const context = resolveLaunch(release, authorization, createTrustedChannelPolicy())

    expect(context.state).toBe('ACTIVE')
    expect(context.products[0].assets).toEqual([
      { path: fixture.entry.path, sha256: fixture.entry.sha256 },
    ])

    const unapproved = resolveLaunch(
      release,
      createTrustedAuthorizationSnapshot(),
      createTrustedChannelPolicy(),
    )
    expect(unapproved.state).toBe('BLOCKED')
    expect(unapproved.products).toEqual([])
  })

  it('keeps the guard-supported SVG extension case-insensitive', () => {
    const fixture = createSyntheticFixture('public/icons/synthetic-approval.SVG')
    expect(PublicationAllowlistSchema.safeParse(fixture.manifest).success).toBe(true)
    expect(validateWithPythonGuard(fixture)).toEqual({ valid: true, errors: [] })
  })

  const structurallyInvalidCases: Array<{
    name: string
    mutate: (fixture: SyntheticFixture) => void
  }> = [
    {
      name: 'legacy string references',
      mutate: ({ entry }) => {
        Reflect.set(entry, 'metadata_review', 'synthetic-reference')
        Reflect.set(entry, 'authorization', 'synthetic-reference')
      },
    },
    {
      name: 'missing reference hash',
      mutate: ({ entry }) => {
        Reflect.deleteProperty(entry.metadata_review, 'sha256')
      },
    },
    {
      name: 'extra reference property',
      mutate: ({ entry }) => {
        Reflect.set(entry.metadata_review, 'reviewer', 'synthetic')
      },
    },
    {
      name: 'reference to a noncanonical document',
      mutate: ({ entry }) => {
        entry.metadata_review.reference =
          'docs/website/OTHER.md#asset-metadata-review-synthetic-001'
      },
    },
    {
      name: 'metadata reference using the authorization anchor type',
      mutate: ({ entry }) => {
        entry.metadata_review.reference =
          'docs/website/DECISIONS_LEDGER.md#asset-publication-authorization-synthetic-001'
      },
    },
    {
      name: 'malformed reference digest',
      mutate: ({ entry }) => {
        entry.authorization.sha256 = 'A'.repeat(64)
      },
    },
    {
      name: 'unsupported asset MIME type',
      mutate: ({ entry }) => {
        Reflect.set(entry, 'type', 'image/png')
      },
    },
    {
      name: 'noninteger asset byte size',
      mutate: ({ entry }) => {
        Reflect.set(entry, 'size_bytes', 1.5)
      },
    },
    {
      name: 'boolean asset byte size',
      mutate: ({ entry }) => {
        Reflect.set(entry, 'size_bytes', true)
      },
    },
    {
      name: 'asset byte size over the guard limit',
      mutate: ({ entry }) => {
        entry.size_bytes = 256_001
      },
    },
    {
      name: 'ambiguous double extension',
      mutate: ({ entry }) => {
        entry.path = 'public/icons/synthetic.svg.svg'
      },
    },
    {
      name: 'traversal path',
      mutate: ({ entry }) => {
        entry.path = 'public/icons/../synthetic.svg'
      },
    },
    {
      name: 'reserved Windows device path',
      mutate: ({ entry }) => {
        entry.path = 'public/icons/CON.svg'
      },
    },
    {
      name: 'placeholder origin metadata',
      mutate: ({ entry }) => {
        entry.origin = 'pending'
      },
    },
    {
      name: 'placeholder license metadata',
      mutate: ({ entry }) => {
        entry.license = 'unknown'
      },
    },
    {
      name: 'placeholder purpose metadata',
      mutate: ({ entry }) => {
        entry.purpose = 'n/a'
      },
    },
    {
      name: 'metadata control character',
      mutate: ({ entry }) => {
        entry.purpose = 'purpose\u0001invalid'
      },
    },
    {
      name: 'metadata over 512 characters',
      mutate: ({ entry }) => {
        entry.purpose = 'x'.repeat(513)
      },
    },
    {
      name: 'unknown manifest entry field',
      mutate: ({ entry }) => {
        Reflect.set(entry, 'reviewed', true)
      },
    },
  ]

  it.each(structurallyInvalidCases)(
    'rejects $name in both contracts',
    ({ mutate }) => {
      const fixture = createSyntheticFixture()
      mutate(fixture)

      expect(PublicationAllowlistSchema.safeParse(fixture.manifest).success).toBe(false)
      expect(validateWithPythonGuard(fixture).valid).toBe(false)
    },
  )

  const guardOnlyFailures: Array<{
    name: string
    mutate: (fixture: SyntheticFixture) => void
  }> = [
    {
      name: 'missing ledger anchor',
      mutate: ({ entry }) => {
        entry.metadata_review.reference =
          'docs/website/DECISIONS_LEDGER.md#asset-metadata-review-missing-001'
      },
    },
    {
      name: 'ledger record hash mismatch',
      mutate: ({ entry }) => {
        entry.metadata_review.sha256 = 'b'.repeat(64)
      },
    },
    {
      name: 'authorization record hash mismatch',
      mutate: ({ entry }) => {
        entry.authorization.sha256 = 'b'.repeat(64)
      },
    },
    {
      name: 'asset bytes hash mismatch',
      mutate: ({ entry }) => {
        entry.sha256 = 'b'.repeat(64)
      },
    },
    {
      name: 'asset byte length mismatch',
      mutate: ({ entry }) => {
        entry.size_bytes += 1
      },
    },
    {
      name: 'record bound to a different path',
      mutate: ({ entry }) => {
        entry.path = 'public/icons/another-synthetic-asset.svg'
      },
    },
  ]

  it.each(guardOnlyFailures)(
    'leaves $name to the canonical guard',
    ({ mutate }) => {
      const fixture = createSyntheticFixture()
      mutate(fixture)

      expect(PublicationAllowlistSchema.safeParse(fixture.manifest).success).toBe(true)
      expect(validateWithPythonGuard(fixture).valid).toBe(false)
    },
  )

  it('requires the allowlisted path to match the scanned public tree', () => {
    const fixture = createSyntheticFixture()
    fixture.publicPaths = []

    expect(PublicationAllowlistSchema.safeParse(fixture.manifest).success).toBe(true)
    expect(validateWithPythonGuard(fixture).valid).toBe(false)
  })
})

describe('institutional asset manifest', () => {
  const institutionalEntry = {
    path: 'public/brand/synthetic-visual.webp',
    type: 'image/webp',
    size_bytes: 128,
    sha256: 'a'.repeat(64),
    origin: 'Synthetic image generated by this test',
    license: 'CC0-1.0 synthetic fixture',
    metadata_review: {
      reference: 'docs/website/DECISIONS_LEDGER.md#asset-metadata-review-synthetic-001',
      sha256: 'b'.repeat(64),
    },
    purpose: 'Exercise the institutional manifest contract only',
    authorization: {
      reference: 'docs/website/DECISIONS_LEDGER.md#asset-publication-authorization-synthetic-001',
      sha256: 'c'.repeat(64),
    },
  }

  it('accepts the empty envelope and one exact, bounded WebP entry', () => {
    expect(InstitutionalAssetManifestSchema.safeParse({ schema_version: 1, entries: [] }).success).toBe(true)
    expect(InstitutionalAssetManifestSchema.safeParse({ schema_version: 1, entries: [institutionalEntry] }).success).toBe(true)
  })

  it('admits only the named SVG wordmark within the SVG size limit', () => {
    const wordmark = { ...institutionalEntry, path: 'public/brand/goodz-wordmark.svg', type: 'image/svg+xml' }
    const parse = (entry: unknown) =>
      InstitutionalAssetManifestSchema.safeParse({ schema_version: 1, entries: [entry] }).success
    expect(parse(wordmark)).toBe(true)
    expect(parse({ ...wordmark, path: 'public/brand/other.svg' })).toBe(false)
    expect(parse({ ...wordmark, type: 'image/webp' })).toBe(false)
    expect(parse({ ...wordmark, size_bytes: 256_001 })).toBe(false)
  })

  it.each([
    { schema_version: 2, entries: [] },
    { schema_version: true, entries: [] },
    { schema_version: 1, entries: null },
    { schema_version: 1, entries: [{}] },
    { schema_version: 1, entries: [], extra: false },
    { schema_version: 1, entries: [{ ...institutionalEntry, path: 'public/catalog/image.webp' }] },
    { schema_version: 1, entries: [{ ...institutionalEntry, type: 'image/jpeg' }] },
    { schema_version: 1, entries: [{ ...institutionalEntry, size_bytes: 750_001 }] },
    { schema_version: 1, entries: [{ ...institutionalEntry, sha256: 'not-a-hash' }] },
    { schema_version: 1, entries: [{ ...institutionalEntry, authorization: 'approved' }] },
    { schema_version: 1, entries: [institutionalEntry, institutionalEntry] },
    null,
  ])('rejects an invalid institutional asset contract: %j', (value) => {
    expect(InstitutionalAssetManifestSchema.safeParse(value).success).toBe(false)
  })
})
