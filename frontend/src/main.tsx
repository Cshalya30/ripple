import '@fontsource-variable/anek-latin/standard.css'
import '@fontsource-variable/anek-tamil/wght.css'
import '@fontsource-variable/anek-devanagari/wght.css'
import '@fontsource/ibm-plex-mono/400.css'
import '@fontsource/ibm-plex-mono/500.css'
import '@fontsource/ibm-plex-mono/600.css'
import '@xyflow/react/dist/base.css'
import './styles/tokens.css'
import './styles/base.css'
import './styles/screens.css'
import './styles/guard.css'
import './lib/i18n'

import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { refetchOnWindowFocus: false, retry: (count, error: any) => count < 1 && (error?.status ?? 500) >= 500, staleTime: 5_000 },
  },
})

function mount() {
  ReactDOM.createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <App />
        </BrowserRouter>
      </QueryClientProvider>
    </React.StrictMode>,
  )
}

// Brand switch (src/brand/brand.ts). __BRAND__ is a build-time literal: a legacy build keeps only the else branch,
// loads only the old CSS above and mounts exactly as before. A rebrand build loads its CSS first, then mounts,
// so the first paint is already in the new brand.
document.documentElement.dataset.brand = __BRAND__
if (__BRAND__ !== 'legacy') {
  void import('./brand/rebrand').then(mount, mount)
} else {
  mount()
}
