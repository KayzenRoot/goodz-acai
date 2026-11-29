import type { NextConfig } from 'next'

const sourceCommit = process.env.SOURCE_COMMIT

if (sourceCommit !== undefined && !/^[a-f0-9]{40}$/i.test(sourceCommit)) {
  throw new Error('SOURCE_COMMIT must be a full Git commit SHA')
}

const nextConfig: NextConfig = {
  output: 'export',
  generateBuildId: () => Promise.resolve(sourceCommit ?? 'web-imp-002-local'),
}

export default nextConfig
