import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

const cssSource = readFileSync(new URL('../src/styles/tokens.css', import.meta.url), 'utf8')
const palette = Object.fromEntries(
  [...cssSource.matchAll(/(--brand-[a-z-]+):\s*(#[A-Fa-f0-9]{6})/g)].map((match) => [
    match[1],
    match[2],
  ]),
)

function relativeLuminance(hex: string): number {
  const channels = [1, 3, 5].map((offset) => Number.parseInt(hex.slice(offset, offset + 2), 16) / 255)
  const linear = channels.map((channel) =>
    channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4,
  )
  return linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722
}

function contrastRatio(foreground: string, background: string): number {
  const values = [relativeLuminance(foreground), relativeLuminance(background)].sort(
    (first, second) => second - first,
  )
  return (values[0] + 0.05) / (values[1] + 0.05)
}

const focusRingAliases = Object.fromEntries(
  [...cssSource.matchAll(/(--focus-ring-(?:inner|outer)):\s*var\((--brand-[a-z-]+)\)/g)].map(
    (match) => [match[1], match[2]],
  ),
)

describe('GOODZ Urban design tokens', () => {
  it('keeps the approved palette in one CSS token source', () => {
    expect(palette).toEqual({
      '--brand-berry-purple': '#450B65',
      '--brand-lime': '#DFFF51',
      '--brand-cream': '#FFF1DD',
      '--brand-deep-plum': '#25102E',
    })
  })

  it('meets AA contrast for the text combinations used by the shell', () => {
    expect(contrastRatio(palette['--brand-cream'], palette['--brand-berry-purple'])).toBeGreaterThanOrEqual(4.5)
    expect(contrastRatio(palette['--brand-lime'], palette['--brand-berry-purple'])).toBeGreaterThanOrEqual(4.5)
    expect(contrastRatio(palette['--brand-deep-plum'], palette['--brand-cream'])).toBeGreaterThanOrEqual(4.5)
    expect(contrastRatio(palette['--brand-deep-plum'], palette['--brand-lime'])).toBeGreaterThanOrEqual(4.5)
  })

  it('rejects Lime text on Cream and keeps variables, fallback font, and reduced motion', () => {
    expect(contrastRatio(palette['--brand-lime'], palette['--brand-cream'])).toBeLessThan(4.5)
    const globalStyles = readFileSync(new URL('../src/app/globals.css', import.meta.url), 'utf8')
    expect(globalStyles).toContain("@import '../styles/tokens.css'")
    expect(globalStyles).not.toMatch(/#[A-Fa-f0-9]{6}/)
    expect(cssSource).toContain('system-ui')
    expect(cssSource).toContain('@media (prefers-reduced-motion: reduce)')
  })

  it('keeps a two-color focus indicator with 3:1 contrast on every shell surface', () => {
    expect(focusRingAliases).toEqual({
      '--focus-ring-inner': '--brand-deep-plum',
      '--focus-ring-outer': '--brand-cream',
    })

    const ringColors = [
      palette[focusRingAliases['--focus-ring-inner']],
      palette[focusRingAliases['--focus-ring-outer']],
    ]
    const shellSurfaces = [
      palette['--brand-berry-purple'],
      palette['--brand-lime'],
      palette['--brand-cream'],
      palette['--brand-deep-plum'],
    ]

    for (const surface of shellSurfaces) {
      expect(Math.max(...ringColors.map((ringColor) => contrastRatio(ringColor, surface)))).toBeGreaterThanOrEqual(3)
    }
    expect(contrastRatio(palette['--brand-deep-plum'], palette['--brand-berry-purple'])).toBeLessThan(3)
    expect(contrastRatio(palette['--brand-cream'], palette['--brand-cream'])).toBeLessThan(3)

    const globalStyles = readFileSync(new URL('../src/app/globals.css', import.meta.url), 'utf8')
    expect(globalStyles).toMatch(/a:focus-visible\s*\{[\s\S]*?box-shadow:\s*0 0 0 2px var\(--focus-ring-inner\)/)
    expect(globalStyles).toMatch(/a:focus-visible\s*\{[\s\S]*?outline:\s*2px solid var\(--focus-ring-outer\)/)
  })
})
