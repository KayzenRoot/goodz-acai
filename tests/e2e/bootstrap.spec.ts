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
  await expect(page.getByRole('heading', { level: 2, name: 'Pré-lançamento' })).toBeVisible()
  await expect(page.getByText('PRE_LAUNCH', { exact: true })).toBeVisible()
  await expect(
    page.getByText('Site em pré-lançamento. Informações comerciais ainda não estão disponíveis.'),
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
  await expect(page.locator('form, img, picture, video, svg, iframe')).toHaveCount(0)

  const destinations = await page.getByRole('link').evaluateAll((links) =>
    links.map((link) => link.getAttribute('href')),
  )
  expect(destinations).toEqual(['#main-content', '#inicio', '#pre-lancamento'])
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

  const heroStyles = await page.locator('#inicio').evaluate((element) =>
    getComputedStyle(element).backgroundColor,
  )
  const contentPadding = await page.locator('#inicio > div').evaluate((element) =>
    getComputedStyle(element).paddingInlineStart,
  )
  expect(heroStyles).not.toBe('rgba(0, 0, 0, 0)')
  expect(Number.parseFloat(contentPadding)).toBeGreaterThan(0)
  expectQuiet(diagnostics)
})

test('layout reflows across all five required viewports without horizontal overflow', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.goto('/')

  for (const width of [320, 375, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    const dimensions = await page.evaluate(() => ({
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: document.documentElement.clientWidth,
    }))
    expect(dimensions.documentWidth).toBeLessThanOrEqual(dimensions.viewportWidth)
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible()
    await expect(page.getByRole('navigation', { name: 'Navegação institucional' })).toBeVisible()
  }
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
  expectQuiet(diagnostics)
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
  await expect(page.getByRole('link', { name: 'Início' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page).toHaveURL(/#inicio$/)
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
  await expect(
    page.getByRole('heading', { level: 1, name: 'Página não encontrada' }),
  ).toBeVisible()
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
