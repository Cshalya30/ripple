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
