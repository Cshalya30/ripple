// A tiny static server for a built frontend (frontend/dist) that forwards /api to a running backend, the way FastAPI
// serves the app in production. Used by legacy-lock.mjs and brand-smoke.mjs so two builds can be compared against
// one backend (same data, same session cookie).
import { createReadStream, existsSync, statSync } from 'node:fs'
import { createServer, request } from 'node:http'
import { extname, join, normalize, resolve } from 'node:path'

const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.ico': 'image/x-icon',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.json': 'application/json', '.webmanifest': 'application/manifest+json',
  '.txt': 'text/plain',
}

export function serveDist(distDir, apiBase, port = 0) {
  const root = resolve(distDir)
  const api = new URL(apiBase)
  const server = createServer((req, res) => {
    const url = new URL(req.url, 'http://local')
    if (url.pathname.startsWith('/api/')) {
      const upstream = request(
        { hostname: api.hostname, port: api.port, path: req.url, method: req.method, headers: { ...req.headers, host: api.host } },
        (up) => { res.writeHead(up.statusCode ?? 502, up.headers); up.pipe(res) },
      )
      upstream.on('error', () => { res.writeHead(502); res.end('backend unreachable') })
      req.pipe(upstream)
      return
    }
    let file = normalize(join(root, decodeURIComponent(url.pathname)))
    if (!file.startsWith(root) || !existsSync(file) || statSync(file).isDirectory()) file = join(root, 'index.html')
    res.writeHead(200, { 'content-type': TYPES[extname(file)] ?? 'application/octet-stream', 'cache-control': 'no-store' })
    createReadStream(file).pipe(res)
  })
  return new Promise((ok) => server.listen(port, '127.0.0.1', () => ok({ server, url: `http://127.0.0.1:${server.address().port}` })))
}
