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
    expect(globalStyles).toMatch(/a:focus-visible,\s*button:focus-visible\s*\{[\s\S]*?box-shadow:\s*0 0 0 var\(--focus-ring-width\) var\(--focus-ring-inner\)/)
    expect(globalStyles).toMatch(/a:focus-visible,\s*button:focus-visible\s*\{[\s\S]*?outline:\s*var\(--focus-ring-width\) solid var\(--focus-ring-outer\)/)
  })

  it('tokenizes focus-ring geometry and the skip-link viewport gap', () => {
    const focusGeometry = Object.fromEntries(
      [...cssSource.matchAll(/(--(?:focus-ring-width|focus-ring-offset|skip-link-edge-gap)):\s*([\d.]+px)/g)].map(
        (match) => [match[1], match[2]],
      ),
    )
    expect(focusGeometry).toEqual({
      '--focus-ring-width': '2px',
      '--focus-ring-offset': '4px',
      '--skip-link-edge-gap': '4px',
    })
    expect(cssSource).toContain(
      '--skip-link-focus-ring-extent: calc(var(--focus-ring-offset) + var(--focus-ring-width))',
    )

    const globalStyles = readFileSync(new URL('../src/app/globals.css', import.meta.url), 'utf8')
    expect(globalStyles).toMatch(/\.skip-link\s*\{[\s\S]*?env\(safe-area-inset-top, 0px\)/)
    expect(globalStyles).toMatch(/\.skip-link\s*\{[\s\S]*?env\(safe-area-inset-left, 0px\)/)
    expect(globalStyles).toMatch(/\.skip-link\s*\{[\s\S]*?var\(--skip-link-edge-gap\)/)
    expect(globalStyles).toMatch(/\.skip-link\s*\{[\s\S]*?var\(--skip-link-focus-ring-extent\)[\s\S]*?var\(--skip-link-focus-ring-extent\)/)
    expect(globalStyles).toMatch(/a:focus-visible,\s*button:focus-visible\s*\{[\s\S]*?outline:\s*var\(--focus-ring-width\) solid var\(--focus-ring-outer\)/)
    expect(globalStyles).toMatch(/a:focus-visible,\s*button:focus-visible\s*\{[\s\S]*?outline-offset:\s*var\(--focus-ring-offset\)/)
  })
})
