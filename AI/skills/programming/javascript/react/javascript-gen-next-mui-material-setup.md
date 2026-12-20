---
name: javascript-gen-next-mui-material-setup
description: "Interactive setup for Next.js + MUI Material (JavaScript): package install, starter boilerplate purge, BASE/ structure, jsconfig aliases, LanguageProvider, ThemeModeProvider, and build."
---

# Next.js + MUI Material Setup (`javascript-gen-next-mui-material-setup`)

## Hard Rules
1. **Purge All Starter Boilerplate**: Delete all `create-next-app` example files/assets (`public/{vercel,next,globe,file,window}.svg`, `Home.module.css`, `pages/api/hello.js`, `app/page.module.css`, default welcome markup/CSS).
2. **Global Language + Default Locale State**: Configure `LanguageProvider` / `useLanguage` tracking both active user locale and app default (`pt-br` primary, `en-us` secondary) backed by `BASE/core/global/content/index.json` + `index.js`.
3. **Dual Theme Readiness**: Wire `_app.js`/`_document.js` (or App Router root layout) with `AppCacheProvider`, `ThemeModeProvider`, `CssBaseline`, and `LanguageProvider`.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (only `.env-example` / `env-example.txt`).

---

## Execution Protocol

1. **Inspect & Confirm Preferences**: Inspect `package.json`, `next.config.*`, `jsconfig.json`, `AI/Desing/`. Ask if unclear: `BASE` dir (`src` default or `.`), package manager (`npm`/`yarn`/`pnpm`), router mode (`pages/` default or `app/`), supported & default languages (`pt-br` + `en-us`), and confirm Next.js + MUI (JS) stack (`javascript-front-admin` interop).
2. **Install Dependencies & Scripts**:
   - Prod: `next react react-dom @mui/material @mui/icons-material @emotion/react @emotion/styled @mui/material-nextjs`
   - Dev: `jest jest-environment-jsdom @testing-library/react @testing-library/jest-dom @testing-library/user-event`
   - `package.json` scripts: `dev`, `build`, `start`, `lint`, `test` (`jest --watchAll=false`).
3. **Delete Starter Boilerplate**: Remove all demo SVGs, `Home.module.css`, `pages/api/hello.js`, and starter demo pages/styles.
4. **Scaffold Canonical `BASE/` Tree**:
   ```text
   BASE/
   ├── core/
   │   ├── global/content/{index.json,index.js}
   │   ├── global/i18n/LanguageContext.js
   │   ├── public/images/
   │   ├── theme/{index.js,lightTheme.js,darkTheme.js,globals.css}
   │   └── templates/
   └── page/
       ├── components/[[PAGE]]/[[PART]]/
       └── home/index.js
   ```
5. **Aliases & Static Assets**:
   - `jsconfig.json`: map `@/* -> ./[[BASE]]/*`, `@core/* -> ./[[BASE]]/core/*`, `@page/* -> ./[[BASE]]/page/*`.
   - `next.config.mjs`: ensure `BASE/core/public/images/` assets resolve cleanly at `/images/...` (with `images: { unoptimized: true }` if static export).
6. **Bootstrap i18n Store & `LanguageProvider`**:
   - Create `BASE/core/global/content/index.json` (minimal `pt-br`/`en-us` JSON if absent) and `index.js` exporting `DEFAULT_LOCALE = "pt-br"`, `SUPPORTED_LOCALES`, `translations = contentData`, and `getTranslationsByLocale(locale)`.
   - Create `BASE/core/global/i18n/LanguageContext.js` with `LanguageProvider({ children, initialLocale })` (persisting via `localStorage` key `"nievo_app_locale"`, exposing `{ locale, defaultLocale, supportedLocales, setLocale, content }`) and `useLanguage()` (throwing if outside provider) with JSDoc comments.
7. **Wire Entrypoints & Jest**:
   - `_app.js` wraps `<Component {...pageProps} />` with `AppCacheProvider` + `ThemeModeProvider` + `CssBaseline` + `LanguageProvider`.
   - `_document.js` wires MUI SSR (`DocumentHeadTags`, `documentGetInitialProps`); `pages/index.js` re-exports `@page/home`.
   - Configure `jest.config.js` (`next/jest` + aliases) and `jest.setup.js` (`@testing-library/jest-dom`).
8. **Verify & Handoff**: Run `npm run build`. Proceed to sibling skills: [theme](./javascript-gen-next-mui-material-theme.md), [text](./javascript-gen-next-mui-material-text.md), [templates](./javascript-gen-next-mui-material-templates.md), [component](./javascript-gen-next-mui-material-component.md), [page](./javascript-gen-next-mui-material-page.md), [test](./javascript-gen-next-mui-material-test.md).
