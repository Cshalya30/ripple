// One place to start the browser for every e2e script.
// BROWSER_PATH (a Chrome, Edge or Chromium executable) wins; otherwise Playwright's own Chromium is used
// (install it once with: npx playwright-core install chromium).
import { chromium } from 'playwright-core'

export async function launchBrowser() {
  const executablePath = process.env.BROWSER_PATH || undefined
  try {
    return await chromium.launch({ executablePath, headless: true })
  } catch (error) {
    console.error(
      executablePath
        ? `Could not start the browser at BROWSER_PATH=${executablePath}.`
        : 'No browser found. Set BROWSER_PATH to a Chrome/Edge/Chromium executable, or run: npx playwright-core install chromium',
    )
    throw error
  }
}

/** Signs this browser context in to its own private copy of the sample factory. */
export async function openSample(ctx, base, sample = 'factory') {
  const ask = () => ctx.request.post(`${base}/api/auth/demo?sample=${sample}`, { headers: { 'X-Ripple': '1' } })
  let r = await ask()
  if (r.status() === 429) { const wait = ((await r.json()).error.details.retry_after_s + 1) * 1000; await new Promise((done) => setTimeout(done, wait)); r = await ask() } // six sample factories a minute
  if (!r.ok()) throw new Error(`The sample factory did not open: ${r.status()} ${await r.text()}`)
}

/** Runs one job after another on several pages at once. */
export async function share(jobs, pages) {
  const left = [...jobs]
  await Promise.all(pages.map(async (page) => { for (let job = left.shift(); job; job = left.shift()) await job(page) }))
}
