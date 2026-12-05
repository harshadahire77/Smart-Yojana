# Smart Yojana — GT04
An independent GovTech frontend prototype built from the provided master prompt. React/Vite, Tailwind, Lucide, Framer Motion, Clerk, React Router, i18next, Axios and React Hot Toast.

## Run locally
1. Install Node.js 20.19+ or 22.12+.
2. Open this folder in VS Code and run `npm install`.
3. Run `npm run dev` and open the address shown in the terminal.
4. Optional: copy `.env.example` to `.env.local`, set a valid Clerk publishable key, then restart Vite. Enable desired sign-in methods in Clerk Dashboard.
5. `npm run build` produces the static production bundle.

## Working local features
Public landing page, search with URL filters, category directory, sample scheme details, bookmarks, profile wizard, interest matching, three-state illustrative rule review, document checkboxes, dashboard, accessible navigation, partial English/Hindi/Marathi strings, browser-dependent voice search, settings, and read-only admin preview. Session storage persists demo state within a tab; no real government records or actual eligibility results are included.

## Backend boundary
This is a frontend prototype, not a production government service. All scheme records are fictional and explicitly labeled. The API client lives at `src/services/api.js`. Chat sends POST `/api/chatbot` with `{question}` and optional Clerk bearer token; expected response is `{answer: string, sources: string[]}`. It reports backend failures honestly. Other features currently use local demo state. Implement FastAPI JWT validation, authorization, data persistence, verified scheme data, RAG and translation/speech services before production. Admin mutations are disabled; enforce roles on the backend. No sensitive document uploads. Configure CORS on FastAPI for the actual frontend origin. Do not place secret keys in Vite environment variables.

## Design notes and limitations
Navy/teal/ivory civic editorial style, custom SVG graphic instead of unlicensed photographs, responsive CSS, reduced motion, basic keyboard accessibility. Native controls and reusable components are used instead of shadcn/ui. Translation covers navigation and hero/search strings only; other copy remains English. No full WCAG audit, production backend, live AI, government source verification, actual authentication test, or admin writes are included. The site does not imply government endorsement.
