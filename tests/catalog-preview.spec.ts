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
  await expect(page.getByRole('button', { name: 'Confirmar simulação' })).toBeHidden()
  await expect(page.getByText('Volume selecionado:')).toBeHidden()
  await expect(page.getByText('Confirme o novo volume para simular os canais.')).toBeVisible()
  await page.getByRole('button', { name: 'Confirmar volume' }).click()
  await expect(page.getByText('Volume selecionado:')).toContainText('300 ml')
  await expect(page.getByRole('button', { name: 'Confirmar simulação' })).toBeVisible()
  expect(new URL(page.url()).searchParams.has('canal')).toBe(false)
  expect(outside).toEqual([])
})

test('rejects duplicate volume and channel selections', async ({ page }) => {
  const detail = '/cardapio/produto-sintetico-teste'
  await page.goto(detail)
  const volume = await page.getByRole('radio', { name: '500 ml' }).inputValue()
  const selection = new URLSearchParams({ volume })
  selection.append('volume', volume)
  selection.set('canal', 'ifood')

  await page.goto(`${detail}?${selection}`)
  await expect(page.getByText('Volume indisponível para este produto.')).toBeVisible()
  await expect(page.getByText('Volume selecionado:')).toHaveCount(0)
  await expect(page.getByRole('button', { name: 'Confirmar simulação' })).toHaveCount(0)

  selection.set('volume', volume)
  selection.append('canal', '99food')
  await page.goto(`${detail}?${selection}`)
  await expect(page.getByText('Volume selecionado:')).toContainText('500 ml')
  await expect(page.getByText('Canal indisponível para simulação.')).toBeVisible()
  await expect(page.getByText('Canal simulado:')).toHaveCount(0)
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

for (const width of [320, 375, 768, 1024, 1440]) {
  test(`catalog and details reflow at ${width} CSS px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 800 })
    await page.goto('/cardapio')
    await expect(page.getByRole('heading', { name: 'Cardápio', level: 1 })).toBeVisible()
    const cards = page.locator('.card')
    await expect(cards).toHaveCount(2)
    const [first, second] = await Promise.all([cards.nth(0).boundingBox(), cards.nth(1).boundingBox()])
    expect(first).not.toBeNull()
    expect(second).not.toBeNull()
    if (width < 768) expect(second?.y).toBeGreaterThan(first?.y ?? 0)
    else expect(second?.x).toBeGreaterThan(first?.x ?? 0)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)

    await page.getByRole('link', { name: 'Açaí autoral (teste)' }).click()
    await page.getByRole('radio', { name: '500 ml' }).check()
    await page.getByRole('button', { name: 'Confirmar volume' }).click()
    await expect(page.locator('#volume-confirmado')).toBeFocused()
    await page.getByRole('radio', { name: 'Canal sintético iFood' }).check()
    await page.getByRole('button', { name: 'Confirmar simulação' }).click()
    await expect(page.locator('#canal-confirmado')).toBeFocused()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
  })
}

test('runs the detail journey with the keyboard and labelled accessible controls', async ({ page }) => {
  await page.goto('/cardapio/produto-sintetico-teste')
  await page.keyboard.press('Tab')
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('link', { name: 'Voltar ao cardápio' })).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('radio', { name: '300 ml' })).toBeFocused()
  await page.keyboard.press('ArrowDown')
  await expect(page.getByRole('radio', { name: '500 ml' })).toBeChecked()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Confirmar volume' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.locator('#volume-confirmado')).toBeFocused()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('radio', { name: 'Canal sintético iFood' })).toBeFocused()
  await page.keyboard.press('ArrowDown')
  await expect(page.getByRole('radio', { name: 'Canal sintético 99Food' })).toBeChecked()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Confirmar simulação' })).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.locator('#canal-confirmado')).toBeFocused()

  const tree = await page.getByRole('main').ariaSnapshot()
  expect(tree).toContain('group "Escolha o volume"')
  expect(tree).toContain('radio "500 ml" [checked]')
  expect(tree).toContain('group "Escolha um canal de teste"')
  expect(tree).toContain('radio "Canal sintético 99Food" [checked]')
})

test('serves only preview routes and the preview stylesheet', async ({ page, request }) => {
  const redirect = await request.get('/', { maxRedirects: 0 })
  expect(redirect.status()).toBe(302)
  expect(redirect.headers().location).toBe('/cardapio')

  const stylesheet = await request.get('/tests/catalog-preview.css')
  expect(stylesheet.status()).toBe(200)
  expect(stylesheet.headers()['content-type']).toContain('text/css')
  expect(await stylesheet.text()).not.toContain('@import')
  await page.goto('/cardapio')
  await expect(page.locator('body')).toHaveCSS('background-color', 'rgb(255, 241, 221)')
  await expect(page.getByRole('banner')).toHaveCSS('background-color', 'rgb(37, 16, 46)')
  expect((await request.head('/cardapio')).status()).toBe(200)

  for (const path of ['/package.json', '/tests/catalog-preview.tsx', '/sitemap.xml']) {
    const response = await request.get(path)
    expect(response.status()).toBe(404)
    expect(await response.text()).toBe('')
  }

  const unsupportedMethod = await request.post('/cardapio')
  expect(unsupportedMethod.status()).toBe(405)
  expect(unsupportedMethod.headers().allow).toBe('GET, HEAD')
})
