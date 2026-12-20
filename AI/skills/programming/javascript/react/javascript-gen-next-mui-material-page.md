---
name: javascript-gen-next-mui-material-page
description: "Assemble Next.js + MUI pages at BASE/page/[[PAGE_NAME]]/index.js with core business logic, content/index.json lookup (creating minimal fallback if missing), and light/dark theme control."
---

# Next.js + MUI Material Page (`javascript-gen-next-mui-material-page`)

## Hard Rules
1. **Canonical Location & Route Wiring**: Implement every page at `BASE/page/[[PAGE_NAME]]/index.js` and re-export/mount from Next.js routing (`pages/[[route]].js` or `app/[[route]]/page.js` with `"use client";` if interactive).
2. **Automatic `content/index.json` Lookup & Minimal Fallback Creation**: Always look up `BASE/core/global/content/index.json` (via `index.js` + `useLanguage`). If missing, **create** a minimal single-entry valid JSON (`pt-br` & `en-us` with one sample entry) + `BASE/core/global/content/index.js` so build/tests succeed, then recommend [text](./javascript-gen-next-mui-material-text.md) to populate full copy.
3. **Business Logic & Theme Owner**: Pages own state, API calls, validation, error/loading states, `useLanguage()`, and `useThemeMode()`, passing sanitized slices and callbacks to section components.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env` (only `.env-example` / `env-example.txt` for `NEXT_PUBLIC_*` names).

---

## Execution Protocol

1. **Locate or Bootstrap `content/index.json`**:
   - If absent, create `BASE/core/global/content/index.json` (`{ "pt-br": { "HOME": { "MAIN": { "SAMPLE": { "header": "Título de exemplo", "image_1_path": "/images/placeholder.png" } } } }, "en-us": { "HOME": { "MAIN": { "SAMPLE": { "header": "Sample title", "image_1_path": "/images/placeholder.png" } } } } }`) and `index.js` (`export const translations = contentData;`).
2. **Ensure Section Components Exist**: Inspect `BASE/page/components/[[PAGE_NAME]]/` vs `AI/Desing/`; create any missing sections via [component](./javascript-gen-next-mui-material-component.md) first.
3. **Implement `BASE/page/[[PAGE_NAME]]/index.js`**:
   - Import `useLanguage` (`@core/global/i18n/LanguageContext`), `useThemeMode` (`@core/theme`), and page section components (`@page/components/[[page]]/[[part]]`).
   - Set `data-testid="[[page]]-page-root"` and `data-theme-mode={mode}` on root `<Box component="main">`, expose locale switcher buttons (`data-testid="locale-switch-${loc}"`), implement business handlers, and pass `copy`, `themeMode`, `onToggleTheme` down.
   - Add JSDoc comments on page component and handlers.
4. **Wire Next.js Route**: `pages/index.js` (`export default HomePage;`) or `app/.../page.js`.
5. **Build & Test Handoff**: Run `npm run build`, then invoke [test](./javascript-gen-next-mui-material-test.md).
