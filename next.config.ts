import { execFileSync } from 'node:child_process'
import { realpathSync } from 'node:fs'
import { isAbsolute, join, relative, sep } from 'node:path'
import type { NextConfig } from 'next'
import { validateBootstrapRelease } from './src/content/release'

const windows = process.platform === 'win32'
const defaultPython = windows
  ? join(process.env.LOCALAPPDATA ?? '', 'Programs', 'Python', 'Python312', 'python.exe')
  : '/usr/bin/python3'
const configuredPython = process.env.GOODZ_PYTHON ??
  (process.env.pythonLocation
    ? join(process.env.pythonLocation, windows ? 'python.exe' : 'bin/python')
    : defaultPython)
if (!isAbsolute(configuredPython)) {
  throw new Error('GOODZ_PYTHON must point to an absolute Python executable')
}
const python = realpathSync(configuredPython)
const fromCheckout = relative(realpathSync(process.cwd()), python)
if (!isAbsolute(fromCheckout) && !fromCheckout.startsWith(`..${sep}`)) {
  throw new Error('Publication Guard requires Python outside the checkout')
}

execFileSync(python, ['-I', 'scripts/validate_source_pack.py'], {
  cwd: process.cwd(),
  stdio: 'inherit',
})

validateBootstrapRelease()

const sourceCommit = process.env.SOURCE_COMMIT

if (sourceCommit !== undefined && !/^[a-f0-9]{40}$/i.test(sourceCommit)) {
  throw new Error('SOURCE_COMMIT must be a full Git commit SHA')
}

const nextConfig: NextConfig = {
  output: 'export',
  generateBuildId: () => Promise.resolve(sourceCommit ?? 'web-imp-002-local'),
}

export default nextConfig
