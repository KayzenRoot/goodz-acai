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

test('home is technical, noindex, styled, and has no purchase controls', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  const response = await page.goto('/')

  expect(response?.status()).toBe(200)
  await expect(page).toHaveTitle(/GOODZ DIGITAL/)
  await expect(page.getByRole('heading', { level: 1, name: 'GOODZ DIGITAL' })).toBeVisible()
  await expect(page.locator('html')).toHaveAttribute('lang', 'pt-BR')
  await expect(page.locator('meta[name="robots"]')).toHaveAttribute(
    'content',
    /noindex.*nofollow/,
  )
  await expect(page.locator('link[rel="canonical"]')).toHaveCount(0)
  await expect(page.getByRole('link')).toHaveCount(0)
  await expect(page.getByRole('button')).toHaveCount(0)

  const mainStyles = await page.locator('main').evaluate((element) => {
    const computed = getComputedStyle(element)
    return {
      background: computed.backgroundColor,
      padding: computed.paddingInlineStart,
    }
  })
  expect(mainStyles.background).not.toBe('rgba(0, 0, 0, 0)')
  expect(Number.parseFloat(mainStyles.padding)).toBeGreaterThan(0)
  expectQuiet(diagnostics)
})

test('layout fits mobile and desktop viewports without horizontal overflow', async ({
  page,
  baseURL,
}) => {
  if (!baseURL) {
    throw new Error('Playwright baseURL is required')
  }
  const diagnostics = await monitorPage(page, baseURL)
  await page.goto('/')

  for (const width of [375, 1440]) {
    await page.setViewportSize({ width, height: 900 })
    const dimensions = await page.evaluate(() => ({
      documentWidth: document.documentElement.scrollWidth,
      viewportWidth: document.documentElement.clientWidth,
    }))
    expect(dimensions.documentWidth).toBeLessThanOrEqual(dimensions.viewportWidth)
  }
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
