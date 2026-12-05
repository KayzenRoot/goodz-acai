import { expect, test } from '@playwright/test'

test('filters the catalog and confirms a volume without a purchase link', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 })
  await page.goto('/cardapio')
  await expect(page.getByText('Preview local · dados de teste')).toBeVisible()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Pular para o conteúdo' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(2)
  await page.getByRole('link', { name: 'Autorais' }).click()
  await expect(page.getByRole('link', { name: 'Autorais' })).toHaveAttribute('aria-current', 'page')
  await expect(page.getByRole('heading', { level: 2 })).toHaveCount(1)
  await page.getByRole('heading', { level: 2 }).getByRole('link').click()
  await expect(page.getByRole('radio', { name: '300 ml' })).not.toBeChecked()
  await expect(page.getByRole('radio', { name: '500 ml' })).not.toBeChecked()
  await page.getByRole('radio', { name: '500 ml' }).check()
  await page.getByRole('button', { name: 'Confirmar volume' }).click()
  await expect(page.getByRole('radio', { name: '500 ml' })).toBeChecked()
  await expect(page.getByText('Volume selecionado:')).toContainText('500 ml')
  await expect(page.locator('a[href^="https:"]')).toHaveCount(0)
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320)
})

test('uses an HTTP 404 for unknown products and rejects foreign variants', async ({ page, request }) => {
  const response = await request.get('/cardapio/inexistente')
  expect(response.status()).toBe(404)
  expect(response.headers()['x-robots-tag']).toBe('noindex, nofollow')
  await page.goto('/cardapio?categoria=PURE')
  await page.getByRole('heading', { level: 2 }).getByRole('link').click()
  await expect(page.getByText('Volume selecionado:')).toContainText('300 ml')
  await page.goto(page.url() + '?volume=sku-inexistente')
  await expect(page.getByText('Volume indisponível para este produto.')).toBeVisible()
  await expect(page.getByText('Volume selecionado:')).toHaveCount(0)
})

test('simulates an authorized channel only after choosing a volume', async ({ page }) => {
  const local = new URL(test.info().project.use.baseURL ?? '').origin
  const outside: string[] = []
  page.on('request', (request) => {
    if (new URL(request.url()).origin !== local) outside.push(request.url())
  })

  await page.goto('/cardapio/produto-sintetico-teste?canal=ifood')
  await expect(page.getByRole('heading', { name: 'Simular escolha de canal' })).toHaveCount(0)
  await page.getByRole('radio', { name: '500 ml' }).check()
  await page.getByRole('button', { name: 'Confirmar volume' }).click()
  const channelRadios = page.getByRole('group', { name: 'Escolha um canal de teste' }).getByRole('radio')
  expect(await channelRadios.evaluateAll((radios) => radios.map((radio) => (radio as HTMLInputElement).value)))
    .toEqual(['ifood', '99food', 'whatsapp'])
  await page.getByRole('radio', { name: 'Canal sintético iFood' }).check()
  await page.getByRole('button', { name: 'Confirmar simulação' }).click()
  await expect(page.getByText('Canal simulado:')).toContainText('iFood')
  await expect(page.getByText('Volume selecionado:')).toContainText('500 ml')
  expect(await page.content()).not.toContain('-test.invalid')

  await page.goto(page.url().replace('canal=ifood', 'canal=externo'))
  await expect(page.getByText('Canal indisponível para simulação.')).toBeVisible()
  await expect(page.getByText('Canal simulado:')).toHaveCount(0)

  await page.getByRole('radio', { name: '300 ml' }).check()
  await page.getByRole('button', { name: 'Confirmar volume' }).click()
  await expect(page.getByText('Volume selecionado:')).toContainText('300 ml')
  expect(new URL(page.url()).searchParams.has('canal')).toBe(false)
  expect(outside).toEqual([])
})

test('keeps preview pages unindexed with descriptive metadata and no sitemap', async ({ page, request }) => {
  const paths = ['/cardapio', '/cardapio/produto-sintetico-teste', '/cardapio/inexistente']
  const titles = new Set<string>()
  const descriptions = new Set<string>()
  for (const [index, path] of paths.entries()) {
    const response = await page.goto(path)
    expect(response?.status()).toBe(index === 2 ? 404 : 200)
    expect(response?.headers()['x-robots-tag']).toBe('noindex, nofollow')
    titles.add(await page.title())
    const description = await page.locator('meta[name="description"]').getAttribute('content')
    expect(description).toBeTruthy()
    descriptions.add(description ?? '')
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute('content', 'noindex, nofollow')
    await expect(page.locator('link[rel="canonical"], script[type="application/ld+json"]')).toHaveCount(0)
  }
  expect(titles.size).toBe(paths.length)
  expect(descriptions.size).toBe(paths.length)
  expect((await request.get('/sitemap.xml')).status()).toBe(404)
})
