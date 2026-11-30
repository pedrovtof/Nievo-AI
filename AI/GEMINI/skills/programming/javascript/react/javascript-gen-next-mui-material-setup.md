---
name: javascript-gen-next-mui-material-setup
description: Interactive workflow and standards for initializing, structuring, configuring i18n/theme providers, cleaning framework boilerplate, installing packages, and building Next.js + MUI Material JavaScript frontend projects.
---

# Next.js + MUI Material Setup Skill

## 1. Overview & Purpose

This skill defines the standard workflow for **initializing, structuring, and maintaining** a **JavaScript Next.js + Material UI (MUI)** frontend project from scratch or onboarding an existing starter repository.

It covers full lifecycle operations (reading, creating, editing, removing starter boilerplate, installing packages, configuring aliases and static assets, and running production builds) and prepares the foundational runtime state so sibling skills in the `javascript-gen-next-mui-material-*` family—orchestrated by the `javascript-front-admin` agent—work seamlessly together.

> [!IMPORTANT]
> **Four Mandatory Setup Rules**:
> 1. **Purge All Framework Starter Boilerplate**: Whenever initializing or cleaning a Next.js starter repository, **DELETE** every pre-created example file and asset shipped by `create-next-app` (default starter page markup, `Home.module.css`, `vercel.svg`, `next.svg`, `globe.svg`, `file.svg`, `window.svg`, `pages/api/hello.js`, and conflicting starter CSS). Never leave default framework demo files in the project.
> 2. **Global Language & Default Locale State**: Configure a global `LanguageProvider` / `useLanguage` hook so the application always knows **both** the user's currently selected language and the application's primary default language (defaulting to `pt-br`, with `en-us` as secondary default), backed by `BASE/core/global/content/index.json` and `BASE/core/global/content/index.js`.
> 3. **Dual Light/Dark Theme Provider Readiness**: Wire the root Next.js shell (`_app.js` / `_document.js` or root layout) with MUI `ThemeProvider`, `CssBaseline`, and `ThemeModeProvider` (`light` and `dark` modes) compatible with `javascript-gen-next-mui-material-theme`.
> 4. **Strict `.env` Prohibition**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`); inspect only `.env-example`, `.env.example`, or `env-example.txt` templates when environment variable names are needed.

---

## 2. Project Initialization & Maintenance Workflow

```mermaid
flowchart TD
    start(["Start: Frontend Setup Requested"]) --> inspect["1. Inspect Workspace, package.json & Next.js Structure"]
    inspect --> ask{"BASE Path, Router, Manager or Languages Unclear?"}
    ask -->|"Yes"| clarify[/"Ask User: BASE Path, Package Manager, Router & Languages"/]
    clarify --> deps
    ask -->|"No"| deps["2. Install Next.js, React, MUI, Icons & Test Dependencies"]
    deps --> purge["3. Delete All Default Framework Boilerplate Files"]
    purge --> dirs["4. Scaffold Canonical BASE Directory Architecture"]
    dirs --> config["5. Configure jsconfig.json Aliases & next.config.mjs Assets"]
    config --> i18n["6. Bootstrap Language State & content/index.json + index.js"]
    i18n --> providers["7. Wire Root _app.js / _document.js (Theme + Language Providers)"]
    providers --> build["8. Run Production Build to Verify Setup"]
    build --> finish(["End: Project Ready for Theme, Text, Templates & Pages"])
```

### Step 1: Inspect Existing Repository & Collect Preferences
Inspect `package.json`, `next.config.*`, `jsconfig.json`, `AI/Desing/`, and `.env-example` / `.env.example` (never `.env*`).

Ask the user for any detail not already established:
1. **`BASE` Directory**: Root source folder where `core/` and `page/` live (e.g., `src` so `BASE` = `src`, or `.` for project root). Default recommendation: `src`.
2. **Package Manager**: `npm`, `yarn`, or `pnpm`.
3. **Next.js Router Mode**: Pages Router (`pages/`) as default for `BASE/page/<PAGE_NAME>/index.js` mapping, or App Router (`app/`).
4. **Supported Languages & Primary Default**: Ask which languages the application supports; default to **`pt-br`** (primary default) and **`en-us`**.
5. **Stack Confirmation (for `javascript-front-admin` Interop)**: When multiple frontend skill families exist (e.g., `javascript-gen-react-mui-material-*`, `javascript-gen-next-mui-material-*`, `javascript-gen-angular-*`, `javascript-gen-vue-*`), confirm that **Next.js + MUI Material (JavaScript)** is the active stack.

### Step 2: Install Core & Test Packages
Install or verify required dependencies in `package.json` using the chosen package manager:

```bash
# Core Next.js + React + MUI Material packages
npm install next react react-dom @mui/material @mui/icons-material @emotion/react @emotion/styled @mui/material-nextjs

# Automated unit & integration testing stack (for javascript-gen-next-mui-material-test)
npm install -D jest jest-environment-jsdom @testing-library/react @testing-library/jest-dom @testing-library/user-event
```

Add standard scripts in `package.json` (`dev`, `build`, `start`, `lint`, `test`):

```json
{
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "test": "jest --watchAll=false"
  }
}
```

### Step 3: Delete All Default Starter / Boilerplate Files
Remove every example file generated by `create-next-app` or starter templates before scaffolding NIEVO modules:
- Remove default starter assets: `public/vercel.svg`, `public/next.svg`, `public/globe.svg`, `public/file.svg`, `public/window.svg`.
- Remove default starter routes/styles: `styles/Home.module.css`, `src/styles/Home.module.css`, `pages/api/hello.js`, `src/pages/api/hello.js`, `app/page.module.css`, `src/app/page.module.css`.
- Replace default starter `pages/index.js` / `app/page.js` and `styles/globals.css` with clean NIEVO shells (never leave framework welcome text, links to `nextjs.org`, or demo counters).

### Step 4: Scaffold Canonical `BASE` Directory Structure
Create the canonical directory tree under `BASE`:

```text
BASE/
├── core/
│   ├── global/
│   │   ├── content/
│   │   │   ├── index.json        # Isolated multi-language text & image paths store
│   │   │   └── index.js          # Exports `translations` and lookup helpers
│   │   └── i18n/
│   │       └── LanguageContext.js # Active user language + app default language state
│   ├── public/
│   │   └── images/               # All managed project images referenced by content/index.json
│   ├── theme/
│   │   ├── index.js              # ThemeModeProvider + useThemeMode (light & dark)
│   │   ├── lightTheme.js
│   │   ├── darkTheme.js
│   │   └── globals.css           # Global CSS custom properties synchronized with theme
│   └── templates/                # Reusable parameterized UI templates (navbar, carousel, footer)
└── page/
    ├── components/               # Page-scoped modular components: BASE/page/components/<PAGE>/<PART>/
    └── home/
        └── index.js              # Page controller/logic & composition root
```

### Step 5: Configure Path Aliases & Image Serving
1. **`jsconfig.json`** (root): Configure `@/` and `@core/` / `@page/` aliases pointing to `BASE/` for clean imports across pages, components, templates, and tests:
   ```json
   {
     "compilerOptions": {
       "baseUrl": ".",
       "paths": {
         "@/*": ["./src/*"],
         "@core/*": ["./src/core/*"],
         "@page/*": ["./src/page/*"]
       }
     }
   }
   ```
2. **Next.js Static Assets & `next.config.mjs`**:
   - Ensure images placed in `BASE/core/public/images/` are served cleanly at `/images/...` (either by syncing/linking into Next.js `public/images/` or serving via Next.js asset pipeline / `images: { unoptimized: true }` when static export is used), keeping `BASE/core/public/images/` as the canonical source of truth controlled by `javascript-gen-next-mui-material-text`.

### Step 6: Bootstrap Language State & `content/index.json` + `content/index.js`
1. Create `BASE/core/global/content/index.json` if it does not yet exist with a minimal valid JSON bootstrap:
   ```json
   {
     "pt-br": {
       "HOME": {
         "HERO": {
           "header": "Bem-vindo",
           "image_1_path": "/images/placeholder.png"
         }
       }
     },
     "en-us": {
       "HOME": {
         "HERO": {
           "header": "Welcome",
           "image_1_path": "/images/placeholder.png"
         }
       }
     }
   }
   ```
2. Create `BASE/core/global/content/index.js` importing the isolated JSON file and exporting `translations` and helper utilities:
   ```javascript
   import contentData from "./index.json";

   export const DEFAULT_LOCALE = "pt-br";
   export const SUPPORTED_LOCALES = Object.keys(contentData);

   /**
    * Exposes all multi-language translations loaded from the isolated JSON store.
    */
   export const translations = contentData;

   /**
    * Resolves the translation tree for the requested locale with fallback to the application default locale.
    * @param {string} locale - Active user locale code (e.g., "pt-br", "en-us").
    * @returns {object} Page-keyed translation object for the resolved locale.
    */
   export function getTranslationsByLocale(locale) {
     return translations[locale] || translations[DEFAULT_LOCALE] || {};
   }
   ```
3. Create `BASE/core/global/i18n/LanguageContext.js` so the entire application tracks both the active user language and the primary default language (`DEFAULT_LOCALE`):
   ```javascript
   import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
   import {
     DEFAULT_LOCALE,
     SUPPORTED_LOCALES,
     getTranslationsByLocale
   } from "../content";

   const STORAGE_KEY = "nievo_app_locale";
   const LanguageContext = createContext(null);

   /**
    * Provides active user language, default application language, and resolved page translations.
    * @param {object} props - Component props.
    * @param {React.ReactNode} props.children - Application subtree.
    * @param {string} [props.initialLocale] - Optional SSR or test initial locale override.
    * @returns {JSX.Element} Provider wrapping application children.
    */
   export function LanguageProvider({ children, initialLocale }) {
     const resolvedDefault = SUPPORTED_LOCALES.includes(DEFAULT_LOCALE)
       ? DEFAULT_LOCALE
       : SUPPORTED_LOCALES[0] || "pt-br";

     const [locale, setLocaleState] = useState(
       initialLocale && SUPPORTED_LOCALES.includes(initialLocale)
         ? initialLocale
         : resolvedDefault
     );

     useEffect(() => {
       if (initialLocale || typeof window === "undefined") return;
       const savedLocale = window.localStorage.getItem(STORAGE_KEY);
       if (savedLocale && SUPPORTED_LOCALES.includes(savedLocale)) {
         setLocaleState(savedLocale);
       }
     }, [initialLocale]);

     /**
      * Updates the active user language when it belongs to the configured locale list.
      * @param {string} nextLocale - Target locale code.
      */
     const setLocale = (nextLocale) => {
       if (!SUPPORTED_LOCALES.includes(nextLocale)) return;
       setLocaleState(nextLocale);
       if (typeof window !== "undefined") {
         window.localStorage.setItem(STORAGE_KEY, nextLocale);
       }
     };

     const value = useMemo(
       () => ({
         locale,
         defaultLocale: resolvedDefault,
         supportedLocales: SUPPORTED_LOCALES,
         setLocale,
         content: getTranslationsByLocale(locale)
       }),
       [locale, resolvedDefault]
     );

     return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
   }

   /**
    * Reads current language state, default locale, switcher, and resolved translations.
    * @returns {{ locale: string, defaultLocale: string, supportedLocales: string[], setLocale: Function, content: object }} Language context state.
    */
   export function useLanguage() {
     const context = useContext(LanguageContext);
     if (!context) {
       throw new Error("useLanguage must be used within a LanguageProvider.");
     }
     return context;
   }
   ```

### Step 7: Wire Root Next.js Entrypoints (`_app.js` / `_document.js` & Jest Config)
1. In `pages/_app.js` (or `src/pages/_app.js`), wrap `<Component {...pageProps} />` with `AppCacheProvider` (from `@mui/material-nextjs/v14-pagesRouter` or matching Next.js version), `ThemeModeProvider`, `CssBaseline`, and `LanguageProvider`.
2. In `pages/_document.js`, integrate MUI SSR document cache (`DocumentHeadTags`, `documentGetInitialProps`) so styles render cleanly without flash of unstyled content.
3. In `pages/index.js`, export the canonical page module from `BASE/page/home/index.js`.
4. Configure `jest.config.js` and `jest.setup.js` using `next/jest` so `npm test` resolves `@/`, `@core/`, `@page/` aliases and `@testing-library/jest-dom` matchers immediately.

### Step 8: Build & Lint Verification
Run the Next.js production build and confirm zero errors:

```bash
npm run build
```

---

## 3. Sibling Skills & Workflow Handoff

After setup finishes, invoke or hand off to the corresponding skill in the `javascript-gen-next-mui-material-*` family:
- Visual design system (Stitch light/dark): [javascript-gen-next-mui-material-theme.md](./javascript-gen-next-mui-material-theme.md)
- Multi-language copy & image paths: [javascript-gen-next-mui-material-text.md](./javascript-gen-next-mui-material-text.md)
- Reusable UI templates: [javascript-gen-next-mui-material-templates.md](./javascript-gen-next-mui-material-templates.md)
- Modular page-section components: [javascript-gen-next-mui-material-component.md](./javascript-gen-next-mui-material-component.md)
- Page assembly & business logic: [javascript-gen-next-mui-material-page.md](./javascript-gen-next-mui-material-page.md)
- Automated UI & integration tests: [javascript-gen-next-mui-material-test.md](./javascript-gen-next-mui-material-test.md)

---

## 4. Verification Checklist

- [ ] Asked user for `BASE` path, package manager, router mode, and supported/default languages (`pt-br` + `en-us` by default).
- [ ] All default Next.js starter/boilerplate files and demo assets deleted.
- [ ] Required Next.js, React, MUI Material, Emotion, Icons, and Jest/RTL packages installed.
- [ ] Canonical `BASE/core/` and `BASE/page/` directory hierarchy created with `jsconfig.json` path aliases.
- [ ] `LanguageProvider` / `useLanguage` tracks both active user locale and primary default locale, importing `BASE/core/global/content/index.json` via `index.js`.
- [ ] Root `_app.js` and `_document.js` (or App Router layout) wrap MUI `ThemeProvider` + `CssBaseline` + `LanguageProvider`.
- [ ] `npm run build` succeeds with zero errors.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
