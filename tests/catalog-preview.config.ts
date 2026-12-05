import { defineConfig } from 'vite'

export default defineConfig({
  appType: 'custom',
  publicDir: false,
  server: { host: '127.0.0.1', port: 4318, strictPort: true },
  plugins: [{
    name: 'goodz-local-catalog',
    configureServer(server) {
      if (server.config.server.host !== '127.0.0.1') {
        throw new Error('O preview do cardápio exige loopback IPv4')
      }
      server.middlewares.use(async (request, response, next) => {
        if (request.method !== 'GET' && request.method !== 'HEAD') return next()
        const url = new URL(request.url ?? '/', 'http://127.0.0.1')
        if (url.pathname !== '/' && url.pathname !== '/cardapio' && !url.pathname.startsWith('/cardapio/')) return next()
        if (url.pathname === '/') {
          response.writeHead(302, { Location: '/cardapio' }).end()
          return
        }
        try {
          const { renderCatalogPreview } = await server.ssrLoadModule('/tests/catalog-preview.tsx')
          const { status, html } = renderCatalogPreview(url)
          response.writeHead(status, {
            'Content-Type': 'text/html; charset=utf-8',
            'X-Robots-Tag': 'noindex, nofollow',
            'Cache-Control': 'no-store',
          }).end(request.method === 'HEAD' ? undefined : html)
        } catch (error) {
          next(error)
        }
      })
    },
  }],
})
