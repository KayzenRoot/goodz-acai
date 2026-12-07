import { expect, test, type Page } from '@playwright/test'

type PageDiagnostics = {
  externalRequests: string[]
  consoleErrors: string[]
  pageErrors: string[]
  failedRequests: string[]
  httpErrors: Array<{
    pathname: string
    status: number
    resourceType: string
  }>
}

type FocusIndicatorObservation = {
  href: string | null
  outlineStyle: string
  outlineWidth: string
  outlineColor: string
  shadowColor: string | null
  ownSurface: string
  adjacentSurface: string
  viewport: { width: number; height: number }
  bounds: { left: number; top: number; right: number; bottom: number }
  centerIsTarget: boolean
}

type SkipLinkGeometryObservation = {
  outlineStyle: string
  outlineWidth: number
  outlineOffset: number
  focusRingExtent: number
  edgeGap: number
  bounds: { left: number; top: number; right: number; bottom: number }
  outerBounds: { left: number; top: number; right: number; bottom: number }
  viewport: { width: number; height: number }
  centerIsTarget: boolean
}

function rgbChannels(color: string): number[] {
  const channels = color.match(/[\d.]+/g)?.slice(0, 3).map(Number)
  if (!channels || channels.length !== 3) {
    throw new Error(`Unexpected computed color: ${color}`)
  }
  return channels
}

function relativeLuminance(color: string): number {
  const [red, green, blue] = rgbChannels(color).map((channel) => channel / 255)
  const linear = [red, green, blue].map((channel) =>
    channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4,
  )
  return linear[0] * 0.2126 + linear[1] * 0.7152 + linear[2] * 0.0722
}

function contrastRatio(first: string, second: string): number {
  const luminance = [relativeLuminance(first), relativeLuminance(second)].sort(
    (a, b) => b - a,
  )
  return (luminance[0] + 0.05) / (luminance[1] + 0.05)
}

async function inspectFocusedControl(page: Page): Promise<FocusIndicatorObservation> {
  return page.evaluate(() => {
    const target = document.activeElement
    if (!(target instanceof HTMLAnchorElement) && !(target instanceof HTMLButtonElement)) {
      throw new Error('Keyboard focus did not land on a link or button')
    }

    const style = getComputedStyle(target)
    const bounds = target.getBoundingClientRect()
    const findSurface = (element: Element | null): string => {
      for (let current = element; current; current = current.parentElement) {
        const color = getComputedStyle(current).backgroundColor
        if (color !== 'rgba(0, 0, 0, 0)' && color !== 'transparent') {
          return color
        }
      }
      return getComputedStyle(document.body).backgroundColor
    }
    const ownSurface = findSurface(target)
    const adjacentSurface = target.classList.contains('skip-link')
      ? getComputedStyle(document.querySelector('.site-header')!).backgroundColor
      : target.closest('.site-header')
        ? getComputedStyle(target.closest('.site-header')!).backgroundColor
        : findSurface(target.parentElement)
    const shadowColor = style.boxShadow.match(/rgba?\([^)]*\)/)?.[0] ?? null
    const hit = document.elementFromPoint(bounds.left + bounds.width / 2, bounds.top + bounds.height / 2)

    return {
      href: target instanceof HTMLAnchorElement ? target.getAttribute('href') : null,
      outlineStyle: style.outlineStyle,
      outlineWidth: style.outlineWidth,
      outlineColor: style.outlineColor,
      shadowColor,
      ownSurface,
      adjacentSurface,
      viewport: { width: window.innerWidth, height: window.innerHeight },
      bounds: { left: bounds.left, top: bounds.top, right: bounds.right, bottom: bounds.bottom },
      centerIsTarget: hit === target || Boolean(hit && target.contains(hit)),
    }
  })
}

async function inspectSkipLinkGeometry(page: Page): Promise<SkipLinkGeometryObservation> {
  return page.locator('.skip-link').evaluate((target) => {
    const style = getComputedStyle(target)
    const bounds = target.getBoundingClientRect()
    const rootStyle = getComputedStyle(document.documentElement)
    const outlineWidth = Number.parseFloat(style.outlineWidth) || 0
    const outlineOffset = Number.parseFloat(style.outlineOffset) || 0
    const focusRingExtent =
      Number.parseFloat(rootStyle.getPropertyValue('--focus-ring-offset')) +
      Number.parseFloat(rootStyle.getPropertyValue('--focus-ring-width'))
    const edgeGap = Number.parseFloat(rootStyle.getPropertyValue('--skip-link-edge-gap'))
    if (!Number.isFinite(focusRingExtent) || !Number.isFinite(edgeGap)) {
      throw new Error('Skip-link focus-ring geometry tokens are missing or invalid')
    }
    const shadowMetrics = style.boxShadow.match(/(-?[\d.]+)px\s+(-?[\d.]+)px\s+(-?[\d.]+)px\s+(-?[\d.]+)px/)
    const shadowExtent = shadowMetrics ? Number.parseFloat(shadowMetrics[4]) : 0
    const outerExtent = Math.max(outlineWidth + outlineOffset, shadowExtent, focusRingExtent)
    const hit = document.elementFromPoint(bounds.left + bounds.width / 2, bounds.top + bounds.height / 2)

    return {
      outlineStyle: style.outlineStyle,
      outlineWidth,
      outlineOffset,
      focusRingExtent,
      edgeGap,
      bounds: { left: bounds.left, top: bounds.top, right: bounds.right, bottom: bounds.bottom },
      outerBounds: {
        left: bounds.left - outerExtent,
        top: bounds.top - outerExtent,
        right: bounds.right + outerExtent,
        bottom: bounds.bottom + outerExtent,
      },
      viewport: { width: window.innerWidth, height: window.innerHeight },
      centerIsTarget: hit === target || Boolean(hit && target.contains(hit)),
    }
  })
}

function expectVisibleFocus(observation: FocusIndicatorObservation): void {
  expect(observation.outlineStyle).toBe('solid')
  expect(observation.outlineWidth).toBe('2px')
  expect(observation.outlineColor).toBe('rgb(255, 241, 221)')
  expect(observation.shadowColor).toBe('rgb(37, 16, 46)')
  const ringColors = [observation.outlineColor, observation.shadowColor!]
  const surfaces = [observation.ownSurface, observation.adjacentSurface]
  for (const surface of surfaces) {
    const bestContrast = Math.max(...ringColors.map((ringColor) => contrastRatio(ringColor, surface)))
    expect(bestContrast).toBeGreaterThanOrEqual(3)
  }
  expect(observation.bounds.left).toBeGreaterThanOrEqual(0)
  expect(observation.bounds.top).toBeGreaterThanOrEqual(0)
  expect(observation.bounds.right).toBeLessThanOrEqual(observation.viewport.width)
  expect(observation.bounds.bottom).toBeLessThanOrEqual(observation.viewport.height)
  expect(observation.centerIsTarget).toBe(true)
}

async function monitorPage(page: Page, baseURL: string): Promise<PageDiagnostics> {
  const origin = new URL(baseURL).origin
  const diagnostics: PageDiagnostics = {
    externalRequests: [],
    consoleErrors: [],
    pageErrors: [],
    failedRequests: [],
    httpErrors: [],
  }

  page.on('console', (message) => {
    if (message.type() === 'error') {
      diagnostics.consoleErrors.push(message.text())
    }
  })
  page.on('pageerror', (error) => {
    diagnostics.pageErrors.push(error.message)
  })
  page.on('requestfailed', (request) => {
    diagnostics.failedRequests.push(request.url())
  })
  page.on('response', (response) => {
    if (response.status() >= 400) {
      diagnostics.httpErrors.push({
        pathname: new URL(response.url()).pathname,
        status: response.status(),
        resourceType: response.request().resourceType(),
      })
    }
  })
  await page.route('**/*', async (route) => {
    const requestUrl = route.request().url()
    if (new URL(requestUrl).origin !== origin) {
      diagnostics.externalRequests.push(requestUrl)
      await route.abort('blockedbyclient')
      return
    }
    await route.continue()
  })

  return diagnostics
}

function expectQuiet(diagnostics: PageDiagnostics): void {
  expect(diagnostics.externalRequests).toEqual([])
  expect(diagnostics.consoleErrors).toEqual([])
  expect(diagnostics.pageErrors).toEqual([])
  expect(diagnostics.failedRequests).toEqual([])
  expect(diagnostics.httpErrors).toEqual([])
}

test('home is an institutional pre-launch shell with no commercial controls', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  const response = await page.goto('/')

  expect(response?.status()).toBe(200)
  await expect(page).toHaveTitle(/GOODZ AÇAÍ/)
  await expect(
    page.getByRole('heading', { level: 1, name: /Bateu vontade\? Vai de GOODZ\./ }),
  ).toBeVisible()
  await expect(page.locator('.urban-hero__caption')).toContainText('pré-lançamento')
  await expect(page.getByText('PRE_LAUNCH', { exact: true })).toHaveCount(0)
  await expect(
    page.getByText('A identidade GOODZ em construção. As informações comerciais ainda não estão disponíveis.'),
  ).toBeVisible()
  await expect(page.locator('html')).toHaveAttribute('lang', 'pt-BR')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute(
    'content',
    /noindex.*nofollow/,
  )
  await expect(page.locator('link[rel="canonical"]')).toHaveCount(0)
  await expect(page.getByRole('banner')).toBeVisible()
  await expect(page.getByRole('navigation', { name: 'Navegação institucional' })).toBeVisible()
  await expect(page.getByRole('main')).toBeVisible()
  await expect(page.getByRole('contentinfo')).toBeVisible()
  await expect(page.getByRole('button')).toHaveCount(0)
  await expect(page.locator('#inicio a, #inicio button')).toHaveCount(0)
  await expect(page.getByRole('link', { name: 'Sobre o lançamento' })).toHaveCount(0)
  await expect(page.locator('form, picture, video, svg, iframe')).toHaveCount(0)
  const images = page.locator('main img')
  await expect(images).toHaveCount(5)
  for (const image of await images.all()) {
    await image.scrollIntoViewIfNeeded()
    const details = await image.evaluate((element) => {
      const imageElement = element as HTMLImageElement
      return {
        src: imageElement.getAttribute('src'),
        alt: imageElement.getAttribute('alt'),
        naturalWidth: imageElement.naturalWidth,
      }
    })
    expect(details.src).toMatch(/^\/brand\/[a-z0-9-]+\.webp$/u)
    expect(details.alt?.length).toBeGreaterThan(10)
    await expect.poll(() => image.evaluate((element) => (element as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
  }

  const destinations = await page.getByRole('link').evaluateAll((links) =>
    links.map((link) => link.getAttribute('href')),
  )
  expect(destinations).toEqual([
    '#main-content',
    '#inicio',
    '#destaques',
    '#sobre-goodz',
    '#inicio',
    '#destaques',
    '#sobre-goodz',
  ])
  await expect(page.getByRole('link', { name: /Cardápio|Como pedir|Fazer pedido/u })).toHaveCount(0)
  await expect(page.getByRole('heading', { name: /Cardápio|Como pedir/u })).toHaveCount(0)
  await expect(page.getByText(/categorias e produtos ainda não estão disponíveis/u)).toHaveCount(0)
  const visualNavigationLink = page
    .getByRole('navigation', { name: 'Navegação do rodapé' })
    .getByRole('link', { name: 'Destaques visuais' })
  await visualNavigationLink.focus()
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#destaques$/)
  await expect(page.getByRole('heading', { name: 'Destaques visuais' })).toBeInViewport()
  const unresolvedAnchors = await page.locator('a[href^="#"]').evaluateAll((links) =>
    links
      .map((link) => link.getAttribute('href')?.slice(1))
      .filter((target) => !target || document.querySelectorAll(`[id="${target}"]`).length !== 1),
  )
  expect(unresolvedAnchors).toEqual([])
  const unresolvedLabels = await page.locator('[aria-labelledby]').evaluateAll((elements) =>
    elements.flatMap((element) =>
      (element.getAttribute('aria-labelledby') ?? '')
        .split(/\s+/)
        .filter((target) => target && document.querySelectorAll(`[id="${target}"]`).length !== 1),
    ),
  )
  expect(unresolvedLabels).toEqual([])

  const heroStyles = await page.locator('#inicio').evaluate((element) => {
    const styles = getComputedStyle(element)
    return { backgroundColor: styles.backgroundColor, backgroundImage: styles.backgroundImage }
  })
  const contentPadding = await page.locator('#inicio > div').evaluate((element) =>
    getComputedStyle(element).paddingInlineStart,
  )
  expect(heroStyles.backgroundColor).not.toBe('rgba(0, 0, 0, 0)')
  expect(heroStyles.backgroundImage).toBe('none')
  expect(Number.parseFloat(contentPadding)).toBeGreaterThan(0)
  expectQuiet(diagnostics)
})

test('PRE_LAUNCH omits catalogue, ordering and channel destinations', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('link', { name: /Cardápio|Como pedir|Fazer pedido|WhatsApp|iFood|99Food/u })).toHaveCount(0)
  await expect(page.getByRole('heading', { name: /Cardápio|Como pedir/u })).toHaveCount(0)
  await expect(page.locator('#main-content')).not.toContainText(
    /categoria|produto disponível|composição|alergênicos|SKU|volume|preço|pedido|canal de compra/iu,
  )

  const destinations = await page.locator('#main-content a').evaluateAll((links) =>
    links.map((link) => link.getAttribute('href')),
  )
  expect(destinations).toEqual([])
})

test('layout reflows across the required viewports without horizontal overflow', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.goto('/')

  for (const [width, expectedTitleSize] of [
    [320, 32],
    [375, 32],
    [767, 38.35],
    [768, 38.4],
    [1024, 51.2],
    [1440, 68],
  ]) {
    await page.setViewportSize({ width, height: 900 })
    const dimensions = await page.evaluate(() => ({
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: document.documentElement.clientWidth,
    }))
    expect(dimensions.documentWidth).toBeLessThanOrEqual(dimensions.viewportWidth)
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    await expect(page.locator('.urban-hero__caption')).toBeVisible()
    const navigationGroups = await page
      .locator('.site-header nav:visible, .site-footer nav:visible')
      .evaluateAll((navigations) =>
        navigations.map((navigation) => {
          const container = navigation.parentElement
          if (!container) throw new Error('Navigation container is missing')
          const navigationBounds = navigation.getBoundingClientRect()
          const containerBounds = container.getBoundingClientRect()
          return {
            centerOffset:
              navigationBounds.left + navigationBounds.width / 2 -
              (containerBounds.left + containerBounds.width / 2),
            links: Array.from(navigation.querySelectorAll('a')).map((link) => {
              const bounds = link.getBoundingClientRect()
              return { height: bounds.height, top: bounds.top }
            }),
          }
        }),
      )
    expect(navigationGroups).toHaveLength(width < 768 ? 1 : 2)
    for (const [index, group] of navigationGroups.entries()) {
      expect(group.links, `navigation link count ${index} at ${width}px`).toHaveLength(3)
      for (const link of group.links) {
        expect(link.height, `navigation target height at ${width}px`).toBeGreaterThanOrEqual(44)
      }
      if (width >= 768) {
        const linkRows = group.links.map((link) => link.top)
        expect(
          Math.max(...linkRows) - Math.min(...linkRows),
          `desktop navigation remains on one row at ${width}px`,
        ).toBeLessThanOrEqual(1)
      }
      if (width >= 640) {
        expect(
          Math.abs(group.centerOffset),
          `desktop navigation is centered at ${width}px`,
        ).toBeLessThanOrEqual(1)
      }
    }
    const titleSize = await page.locator('#hero-title').evaluate((title) =>
      Number.parseFloat(getComputedStyle(title).fontSize),
    )
    expect(titleSize, `hero title scale at ${width}px`).toBeCloseTo(expectedTitleSize, 1)
    const sloganLineHeights = await page.locator('#hero-title > span').evaluateAll((lines) =>
      lines.map((line) => line.getBoundingClientRect().height / Number.parseFloat(getComputedStyle(line).lineHeight)),
    )
    expect(sloganLineHeights).toHaveLength(2)
    for (const height of sloganLineHeights) expect(height, `slogan wraps at ${width}px`).toBeLessThan(1.05)
    const desktopNavigation = page.getByRole('navigation', { name: 'Navegação institucional' })
    const mobileTrigger = page.getByRole('button', { name: 'Abrir navegação' })
    if (width < 768) {
      await expect(desktopNavigation).toBeHidden()
      await expect(mobileTrigger).toBeVisible()
      const mobileHero = await page.locator('#inicio').evaluate((hero) => {
        const content = hero.querySelector('.urban-hero__content')
        const image = hero.querySelector('.urban-hero__image')
        if (!content || !image) throw new Error('Hero content or image is missing')
        const { bottom } = content.getBoundingClientRect()
        const { top, height } = image.getBoundingClientRect()
        return { contentBottom: bottom, imageTop: top, imageHeight: height }
      })
      expect(mobileHero.imageTop).toBeGreaterThanOrEqual(mobileHero.contentBottom - 1)
      expect(mobileHero.imageHeight).toBeGreaterThan(0)
      await expect(page.getByRole('img', { name: /Arte mural conceitual/u })).toHaveCSS('object-fit', 'contain')
      const studyHeadings = page.locator('#destaques').getByRole('heading', { level: 3 })
      const studyRows = await studyHeadings.evaluateAll((headings) =>
        headings.map((heading) => heading.getBoundingClientRect().top),
      )
      expect(studyRows).toHaveLength(3)
      expect(Math.max(...studyRows) - Math.min(...studyRows)).toBeLessThanOrEqual(1)
      const triggerBounds = await mobileTrigger.boundingBox()
      expect(triggerBounds?.width).toBeGreaterThanOrEqual(44)
      expect(triggerBounds?.height).toBeGreaterThanOrEqual(44)
      await expect(page.locator('#mobile-navigation')).toBeHidden()
    } else {
      await expect(desktopNavigation).toBeVisible()
      await expect(mobileTrigger).toBeHidden()
    }
    await expect(page.getByRole('navigation', { name: 'Navegação do rodapé' })).toBeVisible()
  }
  expectQuiet(diagnostics)
})

test('tablet keeps the notice in the dark hero area and the footer slogan together', async ({ page }) => {
  await page.goto('/')
  await page.evaluate(() => document.fonts.ready)

  for (const width of [768, 900, 1023]) {
    await page.setViewportSize({ width, height: 900 })
    const hero = await page.locator('#inicio').boundingBox()
    const notice = await page.locator('.urban-hero__notice').boundingBox()
    if (!hero || !notice) throw new Error('Hero or notice is missing')
    expect(notice.x + notice.width, `notice crosses the midpoint at ${width}px`).toBeLessThanOrEqual(hero.x + hero.width / 2)

    const footerSlogan = page.locator('.site-footer').getByText('Bateu vontade? Vai de GOODZ.', { exact: true })
    const lines = await footerSlogan.evaluate((slogan) =>
      slogan.getBoundingClientRect().height / Number.parseFloat(getComputedStyle(slogan).lineHeight),
    )
    expect(lines, `footer slogan wraps at ${width}px`).toBeCloseTo(1)
  }
})

test('the institutional wordmark and the four local Lato faces render', async ({ page }) => {
  await page.goto('/')
  const wordmarks = page.getByRole('img', { name: 'GOODZ AÇAÍ', exact: true })
  await expect(wordmarks).toHaveCount(2)
  for (const image of await wordmarks.all()) {
    await expect(image).toHaveAttribute('src', '/brand/goodz-wordmark.svg')
    await expect.poll(() => image.evaluate((element) => (element as HTMLImageElement).naturalWidth)).toBeGreaterThan(0)
  }
  const fontResults = await page.evaluate(async () => {
    const faces = ['400', '700', '900', 'italic 900']
    return Promise.all(faces.map(async (style) => {
      const loaded = await document.fonts.load(`${style} 20px Lato`, 'Açaí pré-lançamento')
      return loaded.length === 1 && loaded[0].status === 'loaded'
    }))
  })
  expect(fontResults).toEqual([true, true, true, true])
  const license = await page.request.get('/fonts/OFL.txt')
  expect(license.ok()).toBe(true)
  expect(await license.text()).toContain('SIL Open Font License, Version 1.1')
})

test('mobile navigation opens by keyboard, skips hidden links and closes with focus return', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto('/')

  const trigger = page.locator('button[aria-controls="mobile-navigation"]')
  const navigation = page.locator('#mobile-navigation')
  await expect(trigger).toBeVisible()
  await expect(trigger).toHaveAttribute('aria-expanded', 'false')
  await expect(trigger).toHaveAttribute('aria-controls', 'mobile-navigation')
  await expect(navigation).toBeHidden()

  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Pular para o conteúdo' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(trigger).toBeFocused()
  await page.keyboard.press('Tab')
  const footerNavigation = page.getByRole('navigation', { name: 'Navegação do rodapé' })
  await expect(footerNavigation.getByRole('link', { name: 'Início' })).toBeFocused()

  await page.keyboard.press('Shift+Tab')
  await expect(trigger).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(trigger).toHaveAttribute('aria-expanded', 'true')
  await expect(page.getByRole('button', { name: 'Fechar navegação' })).toBeFocused()
  await expect(navigation).toBeVisible()
  const linkHeights = await navigation.getByRole('link').evaluateAll((links) =>
    links.map((link) => link.getBoundingClientRect().height),
  )
  expect(linkHeights).toHaveLength(3)
  for (const height of linkHeights) expect(height).toBeGreaterThanOrEqual(44)

  await page.keyboard.press('Tab')
  await expect(navigation.getByRole('link', { name: 'Início' })).toBeFocused()
  await page.keyboard.press('Escape')
  await expect(navigation).toBeHidden()
  await expect(page.getByRole('button', { name: 'Abrir navegação' })).toBeFocused()
  await expect(page.getByRole('button', { name: 'Abrir navegação' })).toHaveAttribute(
    'aria-expanded',
    'false',
  )
  expectQuiet(diagnostics)
})

test('mobile navigation closes after a section is selected', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto('/')

  const trigger = page.getByRole('button', { name: 'Abrir navegação' })
  const navigation = page.locator('#mobile-navigation')
  const destination = page.getByRole('heading', { level: 2, name: 'A GOODZ AÇAÍ' })

  await trigger.click()
  await navigation.getByRole('link', { name: 'Sobre a GOODZ' }).focus()
  await page.keyboard.press('Enter')

  await expect(page).toHaveURL(/#sobre-goodz$/)
  await expect(navigation).toBeHidden()
  await expect(page.getByRole('button', { name: 'Abrir navegação' })).toHaveAttribute(
    'aria-expanded',
    'false',
  )
  await expect(destination).toBeInViewport()
  expectQuiet(diagnostics)
})

test('mobile navigation stays closed after switching to desktop and back', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto('/')

  const trigger = page.getByRole('button', { name: 'Abrir navegação' })
  const mobileNavigation = page.locator('#mobile-navigation')
  await trigger.click()
  await expect(mobileNavigation).toBeVisible()

  await page.setViewportSize({ width: 1024, height: 900 })
  await expect(mobileNavigation).toBeHidden()
  await expect(page.getByRole('navigation', { name: 'Navegação institucional' })).toBeVisible()

  await page.setViewportSize({ width: 375, height: 812 })
  await expect(mobileNavigation).toBeHidden()
  await expect(page.getByRole('button', { name: 'Abrir navegação' })).toHaveAttribute(
    'aria-expanded',
    'false',
  )
  expectQuiet(diagnostics)
})

test('mobile navigation closes when the user taps outside the menu', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.setViewportSize({ width: 375, height: 812 })
  await page.goto('/')

  const trigger = page.getByRole('button', { name: 'Abrir navegação' })
  const navigation = page.locator('#mobile-navigation')
  await trigger.click()
  await expect(navigation).toBeVisible()

  await page.getByRole('heading', { level: 1 }).click()

  await expect(navigation).toBeHidden()
  await expect(page.getByRole('button', { name: 'Abrir navegação' })).toHaveAttribute(
    'aria-expanded',
    'false',
  )
  expectQuiet(diagnostics)
})

test('skip link is first in the keyboard order and reaches the main content', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.goto('/')

  const skipLink = page.getByRole('link', { name: 'Pular para o conteúdo' })
  await page.keyboard.press('Tab')
  await expect(skipLink).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#main-content$/)
  await expect(page.getByRole('main')).toBeFocused()
  await page.keyboard.press('Tab')
  expect(await page.locator('header').evaluate((header) => header.contains(document.activeElement))).toBe(false)
  expectQuiet(diagnostics)
})

test('404 skip link moves focus to main and the next Tab skips the header', async ({ page }) => {
  const response = await page.goto('/path-that-does-not-exist')
  expect(response?.status()).toBe(404)

  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Pular para o conteúdo' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#main-content$/)
  await expect(page.getByRole('main')).toBeFocused()
  await page.keyboard.press('Tab')
  expect(await page.locator('header').evaluate((header) => header.contains(document.activeElement))).toBe(false)
})

test('institutional navigation works by keyboard and honors reduced motion', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/')

  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Pular para o conteúdo' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(
    page.getByRole('navigation', { name: 'Navegação institucional' }).getByRole('link', { name: 'Início' }),
  ).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#inicio$/)
  const institutionalNavigation = page.getByRole('navigation', { name: 'Navegação institucional' })
  const readNavigationDecorations = () =>
    institutionalNavigation.locator('a').evaluateAll((links) =>
      links.map((link) => ({
        href: link.getAttribute('href'),
        line: getComputedStyle(link).textDecorationLine,
        color: getComputedStyle(link).textDecorationColor,
      })),
    )
  const homeActive = await readNavigationDecorations()
  expect(homeActive[0]).toEqual({
    href: '#inicio',
    line: 'underline',
    color: 'rgb(223, 255, 81)',
  })

  for (const [index, name, href] of [
    [1, 'Destaques visuais', '#destaques'],
    [2, 'Sobre a GOODZ', '#sobre-goodz'],
  ] as const) {
    await institutionalNavigation.getByRole('link', { name }).click()
    await page.mouse.move(0, 0)
    await expect(page).toHaveURL(new URL(href, baseURL).href)
    const decorations = await readNavigationDecorations()
    expect(decorations.filter(({ line }) => line === 'underline')).toEqual([
      { href, line: 'underline', color: 'rgb(223, 255, 81)' },
    ])
    expect(decorations[index].href).toBe(href)
  }
  const reducedMotion = await page.evaluate(() => ({
    scrollBehavior: getComputedStyle(document.documentElement).scrollBehavior,
    duration: getComputedStyle(document.documentElement).getPropertyValue('--motion-duration').trim(),
  }))
  expect(reducedMotion).toEqual({ scrollBehavior: 'auto', duration: '0s' })
  expectQuiet(diagnostics)
})

test('missing paths serve the exported 404 page with a real HTTP 404', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  const response = await page.goto('/path-that-does-not-exist')

  expect(response?.status()).toBe(404)
  await expect(page.locator('.site-header nav')).toHaveCount(0)
  await expect(page.locator('.site-header button')).toHaveCount(0)
  await expect(
    page.getByRole('heading', { level: 1, name: '404 Página não encontrada' }),
  ).toBeVisible()
  await expect(page.locator('main').getByText('404', { exact: true })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Voltar ao início' })).toHaveAttribute(
    'href',
    '/',
  )
  await expect(page.getByRole('link', { name: 'GOODZ AÇAÍ' })).toHaveAttribute('href', '/')
  const robotsDirectives = await page.locator('meta[name="robots"]').evaluateAll((metas) =>
    metas.flatMap((meta) =>
      (meta.getAttribute('content') ?? '')
        .split(',')
        .map((directive) => directive.trim()),
    ),
  )
  expect(robotsDirectives).toContain('noindex')
  expect(robotsDirectives).toContain('nofollow')
  expect(robotsDirectives.every((directive) => ['noindex', 'nofollow'].includes(directive))).toBe(true)
  for (const width of [320, 375, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    const dimensions = await page.evaluate(() => ({
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: document.documentElement.clientWidth,
    }))
    expect(dimensions.documentWidth).toBeLessThanOrEqual(dimensions.viewportWidth)
  }
  expect(diagnostics.externalRequests).toEqual([])
  expect(diagnostics.failedRequests).toEqual([])
  expect(diagnostics.pageErrors).toEqual([])
  expect(diagnostics.httpErrors).toEqual([
    {
      pathname: '/path-that-does-not-exist',
      status: 404,
      resourceType: 'document',
    },
  ])
  expect(diagnostics.consoleErrors).toHaveLength(1)
  expect(diagnostics.consoleErrors[0]).toContain('404')
})

test('Home and 404 links and controls have visible contrasting keyboard focus at narrow and wide widths', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }

  for (const path of ['/', '/path-that-does-not-exist']) {
    for (const width of [320, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      await page.goto(path)
      await page.evaluate(async () => { await document.fonts.ready })
      const focusableElements = page.locator('a[href]:visible, button:visible')
      const expectedControls = await focusableElements.evaluateAll((elements) =>
        elements.map((element) => ({
          tag: element.tagName,
          href: element.getAttribute('href'),
        })),
      )

      for (const expectedControl of expectedControls) {
        await page.keyboard.press('Tab')
        await expect.poll(
          async () => page.evaluate(() => {
            const bounds = document.activeElement?.getBoundingClientRect()
            return Boolean(bounds && bounds.top >= 0 && bounds.bottom <= window.innerHeight)
          }),
          { message: `Keyboard focus must be fully in view at ${path} ${width}px: ${expectedControl.href ?? expectedControl.tag}` },
        ).toBe(true)
        const observation = await inspectFocusedControl(page)
        expect(observation.href).toBe(expectedControl.tag === 'A' ? expectedControl.href : null)
        expectVisibleFocus(observation)
      }
    }
  }
})

test('404 return-to-Home link works by keyboard after the skip link and brand link', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const response = await page.goto('/path-that-does-not-exist')
  expect(response?.status()).toBe(404)

  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Pular para o conteúdo' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'GOODZ AÇAÍ' })).toBeFocused()
  await page.keyboard.press('Tab')
  const returnLink = page.getByRole('link', { name: 'Voltar ao início' })
  await expect(returnLink).toBeFocused()
  await page.keyboard.press('Enter')

  await expect(page).toHaveURL(new URL('/', baseURL).href)
  await expect(page.getByRole('heading', { level: 1, name: /Bateu vontade\? Vai de GOODZ\./ })).toBeVisible()
})

test('skip-link focus ring stays inside the viewport on Home and 404 at every required width', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }

  for (const [path, status] of [['/', 200], ['/path-that-does-not-exist', 404]] as const) {
    for (const width of [320, 375, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: 900 })
      const response = await page.goto(path)
      expect(response?.status()).toBe(status)

      const skipLink = page.getByRole('link', { name: 'Pular para o conteúdo' })
      const hidden = await inspectSkipLinkGeometry(page)
      expect(hidden.outerBounds.bottom, `${path} ${width}px hidden focus ring`).toBeLessThanOrEqual(0)

      await page.keyboard.press('Tab')
      await expect(skipLink).toBeFocused()
      const focused = await inspectSkipLinkGeometry(page)
      expect(focused.outlineStyle).toBe('solid')
      expect(focused.outlineWidth).toBe(2)
      expect(focused.outlineOffset).toBe(4)
      expect(focused.focusRingExtent).toBe(6)
      expect(focused.outerBounds.left, `${path} ${width}px left focus ring`).toBeGreaterThanOrEqual(focused.edgeGap)
      expect(focused.outerBounds.top, `${path} ${width}px top focus ring`).toBeGreaterThanOrEqual(focused.edgeGap)
      expect(focused.outerBounds.right, `${path} ${width}px right focus ring`).toBeLessThanOrEqual(width - focused.edgeGap)
      expect(focused.outerBounds.bottom, `${path} ${width}px bottom focus ring`).toBeLessThanOrEqual(focused.viewport.height - focused.edgeGap)
      expect(focused.centerIsTarget).toBe(true)

      await page.keyboard.press('Enter')
      await expect(page).toHaveURL(/#main-content$/)
      await expect(page.getByRole('main')).toBeFocused()
    }
  }
})

test('pre-launch exports no catalog, product page, or unconfirmed sitemap', async ({ request }) => {
  for (const path of ['/cardapio', '/cardapio/produto-sintetico-teste', '/sitemap.xml']) {
    const response = await request.get(path)
    expect(response.status()).toBe(404)
    expect(await response.text()).toContain('Página não encontrada')
  }
})
