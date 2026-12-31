// Notes on the page for the people building it. Only in "npm run dev": the production build fails if any of it gets in (see astro.config.mjs).
import { Agentation } from 'agentation'
import { createElement } from 'react'
import { createRoot } from 'react-dom/client'
createRoot(document.body.appendChild(document.createElement('div'))).render(createElement(Agentation))
