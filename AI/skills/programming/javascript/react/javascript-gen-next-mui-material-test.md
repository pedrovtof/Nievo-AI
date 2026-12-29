---
name: javascript-gen-next-mui-material-test
description: Jest + React Testing Library unit and integration tests covering Next.js + MUI screens, div sections, templates, pt-br/en-us copy, and light/dark themes.
---

# Next.js + MUI Material Test Generator (`javascript-gen-next-mui-material-test`)

## Hard Rules
1. **Implementation Readiness Gate**: Verify `BASE/page/[[PAGE_NAME]]/index.js`, `BASE/page/components/[[PAGE_NAME]]/*`, and referenced `BASE/core/templates/*` already exist before writing tests. If any are missing, **STOP** and instruct completion first.
2. **Screen, `div`/Section, Template, Locale & Theme Coverage**: Every new/modified screen and meaningful `div`/section must test rendered structure (`data-testid`), `content/index.json` copy in `pt-br` and switching to `en-us`, image `src`/`alt`, template behaviors, interactive flows (`@testing-library/user-event`), and both `light` and `dark` themes (`data-theme-mode`).
3. **Mandatory Execution & Green Pass**: Always run `npm test -- --watchAll=false --verbose` (and `npm run build`), fix failures/mocks, and report observed output — never claim passes without running.
4. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`; mock external APIs and never embed real secrets in test fixtures.

---

## Execution Protocol

1. **Pre-Flight Check**: Locate page, components, templates, `content/index.json`, `jest.config.js`, and `jest.setup.js` (scaffold Jest config via `next/jest` if missing). Stop if target UI modules are absent.
2. **Ensure `BASE/core/test-utils/renderWithProviders.js`**:
   Wrap UI with `<ThemeModeProvider initialMode={mode}><LanguageProvider initialLocale={locale}>{ui}</LanguageProvider></ThemeModeProvider>` (clearing `window.localStorage` per render, defaulting to `mode = "light"`, `locale = "pt-br"`, with JSDoc).
3. **Write Unit & Integration Tests** (`BASE/page/[[page]]/index.test.js`, `BASE/page/components/[[page]]/[[part]]/index.test.js`, `BASE/core/templates/[[Template]].test.js`):
   - Mock `next/head` cleanly when testing Next Pages Router pages.
   - Assert `[[page]]-page-root`, `[[page]]-[[part]]-section`, template `div` items/navigation/empty-state, `pt-br` text -> click `locale-switch-en-us` -> `en-us` text, and `data-theme-mode="light"` -> toggle -> `"dark"`.
4. **Execute & Verify**:
   ```bash
   npm test -- --watchAll=false --verbose
   npm run build
   ```
   Confirm zero failures and zero skipped tests.
