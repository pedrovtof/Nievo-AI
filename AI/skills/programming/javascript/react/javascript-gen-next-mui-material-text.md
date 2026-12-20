---
name: javascript-gen-next-mui-material-text
description: Interactive multi-language copy management (pt-br/en-us default) in isolated BASE/core/global/content/index.json (+ index.js translations wrapper) and BASE/core/public/images/ governance.
---

# Next.js + MUI Material Text & Image Content (`javascript-gen-next-mui-material-text`)

## Hard Rules
1. **Confirm Target Languages (Default `pt-br` & `en-us`)**: Always ask the user which languages to support and which is primary default (`pt-br` default, `en-us` baseline). Sync `DEFAULT_LOCALE` in `BASE/core/global/i18n/LanguageContext.js`.
2. **Isolated Pure JSON + `translations` Export**: Store all human-facing text and image paths in `BASE/core/global/content/index.json` as pure valid JSON structured `[[locale]] -> [[PAGE_NAME]] -> [[COMPONENT_NAME]] -> [[SECTION_KEY]]`, re-exported via `BASE/core/global/content/index.js` (`export const translations = contentData;` + `getTranslationsByLocale`).
3. **Centralized Image Governance**: Store all static images in `BASE/core/public/images/[[page_or_shared]]/`, reference them in `index.json` (`image_*_path: "/images/..."`), and pair every path with a localized `*_alt` key.
4. **Fallback Compatibility & Zero `.env` Reads**: Expand minimal skeletons created by [page](./javascript-gen-next-mui-material-page.md) without dropping existing keys. Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Confirm Languages** with user (`pt-br` primary + `en-us` + any extras).
2. **Inspect Existing Assets**: Read `BASE/core/global/content/index.json`, `index.js`, `BASE/core/public/images/`, `BASE/page/`, and `AI/Desing/`.
3. **Update `index.json` & `index.js`**:
   ```json
   {
     "pt-br": {
       "HOME": { "HERO": { "XTPO": { "header": "...", "image_1_path": "/images/home/hero.png", "image_1_alt": "..." } } }
     },
     "en-us": {
       "HOME": { "HERO": { "XTPO": { "header": "...", "image_1_path": "/images/home/hero.png", "image_1_alt": "..." } } }
     }
   }
   ```
   Ensure `BASE/core/global/content/index.js` exports `DEFAULT_LOCALE`, `SUPPORTED_LOCALES`, `translations`, and `getTranslationsByLocale(locale)`.
4. **Verify Image Files**: Confirm every `*_path` exists under `BASE/core/public/images/` (reachable at `/images/...`) or flag missing assets.
5. **Validate JSON & Cross-Locale Key Parity**: Parse `index.json`, assert `pt-br` & `en-us` exist, and verify flattened key sets match identically across all locales via `node -e`.
