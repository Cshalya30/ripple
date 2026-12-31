import '@fontsource-variable/anek-kannada/wght.css'
import '@fontsource-variable/anek-tamil/wght.css'
import '@fontsource-variable/anek-devanagari/wght.css'
import './styles/brand.css'
import './styles/tokens.css'
import './styles/base.css'
import './styles/screens.css'
import './styles/bank.css'
import './styles/guard.css'
import './styles/desk.css'
import './styles/papers.css'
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

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <App />
      </BrowserRouter>
    </QueryClientProvider>
  </React.StrictMode>,
)

// Notes on the page for the people building it. Only in "npm run dev": the production build fails if any of it gets in (see vite.config.ts).
if (import.meta.env.DEV) {
  void import('agentation').then(({ Agentation }) => {
    ReactDOM.createRoot(document.body.appendChild(document.createElement('div'))).render(<Agentation />)
  })
}
