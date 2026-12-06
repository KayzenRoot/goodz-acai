import { readFileSync } from 'node:fs'
import { defineConfig } from 'vite'

const host = '127.0.0.1'
const stylesheetPath = '/tests/catalog-preview.css'
const responseHeaders = {
  'X-Robots-Tag': 'noindex, nofollow',
  'Cache-Control': 'no-store',
  'X-Content-Type-Options': 'nosniff',
}

export default defineConfig({
  appType: 'custom',
  publicDir: false,
  server: { host, port: 4318, strictPort: true, cors: false, ws: false },
  plugins: [{
    name: 'goodz-local-catalog',
    configureServer(server) {
      if (server.config.server.host !== host) {
        throw new Error('O preview do cardápio exige loopback IPv4')
      }
      const stylesheet = Buffer.concat([
        readFileSync(new URL('../src/styles/tokens.css', import.meta.url)),
        Buffer.from('\n'),
        readFileSync(new URL('./catalog-preview.css', import.meta.url)),
      ])

      server.middlewares.use(async (request, response) => {
        const authority = `${host}:${request.socket.localPort}`
        if (request.headers.host !== authority) {
          response.writeHead(403, responseHeaders).end()
          return
        }
        if (request.method !== 'GET' && request.method !== 'HEAD') {
          response.writeHead(405, { ...responseHeaders, Allow: 'GET, HEAD' }).end()
          return
        }

        try {
          const url = new URL(request.url ?? '/', `http://${authority}`)
          const sendBody = request.method === 'GET'

          if (url.pathname === '/') {
            response.writeHead(302, { ...responseHeaders, Location: '/cardapio' }).end()
            return
          }
          if (url.pathname === stylesheetPath) {
            response.writeHead(200, { ...responseHeaders, 'Content-Type': 'text/css; charset=utf-8' })
              .end(sendBody ? stylesheet : undefined)
            return
          }
          if (url.pathname !== '/cardapio' && !url.pathname.startsWith('/cardapio/')) {
            response.writeHead(404, responseHeaders).end()
            return
          }

          const { renderCatalogPreview } = await server.ssrLoadModule('/tests/catalog-preview.tsx')
          const { status, html } = renderCatalogPreview(url)
          response.writeHead(status, { ...responseHeaders, 'Content-Type': 'text/html; charset=utf-8' })
            .end(sendBody ? html : undefined)
        } catch {
          response.writeHead(500, responseHeaders).end()
        }
      })
    },
  }],
})
