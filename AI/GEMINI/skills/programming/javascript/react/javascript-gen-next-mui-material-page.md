---
name: javascript-gen-next-mui-material-page
description: Standards and workflow for building Next.js + MUI Material pages under BASE/page/<PAGE_NAME>/index.js that orchestrate section components, core business logic, multi-language content loading (with empty fallback creation), and light/dark theme control.
---

# Next.js + MUI Material Page Skill

## 1. Overview & Purpose

This skill defines the workflow for creating and maintaining **pages** in a Next.js + MUI Material JavaScript application.

A page module under `BASE/page/<PAGE_NAME>/index.js` (e.g., `BASE/page/home/index.js`) acts as the **orchestrator and business-logic owner** for a screen: it imports section components from `BASE/page/components/<PAGE_NAME>/`, manages state, API interactions, and theme/language controls, and wires cleanly into Next.js routing (`pages/` or `app/`).

> [!IMPORTANT]
> **Four Non-Negotiable Page Rules**:
> 1. **Canonical Page Location & Route Wiring**: Implement every page under `BASE/page/<PAGE_NAME>/index.js` (e.g., `BASE/page/home/index.js`) and expose it from the corresponding Next.js route entrypoint (`pages/index.js`, `pages/<route>.js`, or `app/<route>/page.js`).
> 2. **Automatic `content/index.json` Discovery & Empty Fallback Creation**: Every page **MUST** look up and import `BASE/core/global/content/index.json` (via `BASE/core/global/content/index.js` and `useLanguage`). If `BASE/core/global/content/index.json` does **not** exist yet, this skill **creates** a minimal valid template JSON containing a single sample entry so the page compiles, loads, and passes initial smoke tests, then advises running `javascript-gen-next-mui-material-text` to populate full copy.
> 3. **Business Logic & Theme Administration**: The page owns core business logic (data fetching, form/action state, service calls, error/loading states), active language switching, and light/dark theme management (`useThemeMode`), passing sanitized props and callbacks down to child components.
> 4. **Strict `.env` Prohibition**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`); use only `.env-example` / `.env.example` / `env-example.txt` when verifying public environment variable names (`NEXT_PUBLIC_*`).

---

## 2. Page Assembly Workflow

```mermaid
flowchart TD
    start(["Start: Create or Update Page"]) --> content_check["1. Check BASE/core/global/content/index.json & index.js"]
    content_check --> has_json{"index.json Exists?"}
    has_json -->|"No"| scaffold_json["2A. Create Minimal Single-Entry Template index.json (+ index.js)"]
    has_json -->|"Yes"| comp_check
    scaffold_json --> comp_check["2B. Inspect Required Section Components in BASE/page/components/PAGE_NAME/"]
    comp_check --> missing_comp{"Any Page Components Missing?"}
    missing_comp -->|"Yes"| build_comp["3A. Create Missing Components via javascript-gen-next-mui-material-component"]
    missing_comp -->|"No"| page_impl
    build_comp --> page_impl["3B. Implement BASE/page/PAGE_NAME/index.js (Logic, State, Theme & Props)"]
    page_impl --> route["4. Wire Next.js Route Entrypoint (pages/ or app/)"]
    route --> build["5. Run npm run build"]
    build --> test_handoff["6. Proceed to javascript-gen-next-mui-material-test"]
    test_handoff --> finish(["End: Page Built & Ready for Testing"])
```

### Step 1: Locate or Bootstrap `BASE/core/global/content/index.json`
1. Check whether `BASE/core/global/content/index.json` exists.
2. If **missing**, create a minimal valid JSON skeleton containing a single placeholder entry for `pt-br` and `en-us` (matching the `javascript-gen-next-mui-material-text` structure) plus `BASE/core/global/content/index.js` (`export const translations = contentData;`) so imports never fail and the page loads immediately for testing:

```json
{
  "pt-br": {
    "HOME": {
      "MAIN": {
        "SAMPLE": {
          "header": "Título de exemplo",
          "image_1_path": "/images/placeholder.png"
        }
      }
    }
  },
  "en-us": {
    "HOME": {
      "MAIN": {
        "SAMPLE": {
          "header": "Sample title",
          "image_1_path": "/images/placeholder.png"
        }
      }
    }
  }
}
```

### Step 2: Verify or Create Section Components
Inspect `BASE/page/components/<PAGE_NAME>/` against the screen layout in `AI/Desing/`. For every missing section (e.g., `header`, `hero`, `highlights`, `bottom`), invoke `javascript-gen-next-mui-material-component` before assembling the page.

### Step 3: Implement Page Business Logic, Theme Control & Composition
Create `BASE/page/<PAGE_NAME>/index.js`:
- Import `translations` / `useLanguage` (`@core/global/i18n/LanguageContext`) and `useThemeMode` (`@core/theme`).
- Handle core business logic (state transitions, API requests, validation, error handling, theme toggling, language switching) inside the page component or dedicated page hooks.
- Pass translated copy slices, computed state, and callbacks to section components.

Example (`BASE/page/home/index.js`):

```javascript
import React, { useState } from "react";
import Head from "next/head";
import Box from "@mui/material/Box";
import Container from "@mui/material/Container";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import Button from "@mui/material/Button";
import { useLanguage } from "@core/global/i18n/LanguageContext";
import { useThemeMode } from "@core/theme";
import HomeHighlights from "@page/components/home/highlights";
import HomeBottom from "@page/components/home/bottom";

/**
 * Home page orchestrating core business state, active language content,
 * light/dark theme controls, and modular page-section components.
 * @returns {JSX.Element} Complete Home page view.
 */
export default function HomePage() {
  const { locale, setLocale, supportedLocales, content } = useLanguage();
  const { mode, toggleMode } = useThemeMode();
  const [selectedActionCount, setSelectedActionCount] = useState(0);

  const pageCopy = content.HOME || {};
  const heroCopy = pageCopy.HERO?.XTPO || pageCopy.MAIN?.SAMPLE || {};

  /**
   * Handles primary page business action triggered by user interaction.
   */
  const handlePrimaryAction = () => {
    setSelectedActionCount((prev) => prev + 1);
  };

  return (
    <>
      <Head>
        <title>{heroCopy.header || "Home"}</title>
      </Head>

      <Box
        component="main"
        data-testid="home-page-root"
        data-theme-mode={mode}
        sx={{
          minHeight: "100vh",
          display: "flex",
          flexDirection: "column",
          bgcolor: "background.default",
          color: "text.primary"
        }}
      >
        <Container maxWidth="lg" sx={{ py: 6, flexGrow: 1 }}>
          <Stack spacing={3} data-testid="home-hero-section">
            <Stack direction="row" spacing={1} justifyContent="flex-end">
              {supportedLocales.map((loc) => (
                <Button
                  key={loc}
                  size="small"
                  variant={locale === loc ? "contained" : "outlined"}
                  data-testid={`locale-switch-${loc}`}
                  onClick={() => setLocale(loc)}
                >
                  {loc.toUpperCase()}
                </Button>
              ))}
            </Stack>

            <Typography variant="h3" component="h1">
              {heroCopy.header}
            </Typography>

            {heroCopy.cta_label && (
              <Box>
                <Button
                  variant="contained"
                  data-testid="home-primary-cta"
                  onClick={handlePrimaryAction}
                >
                  {heroCopy.cta_label}
                </Button>
              </Box>
            )}

            <HomeHighlights copy={pageCopy.HIGHLIGHTS} actionCount={selectedActionCount} />
          </Stack>
        </Container>

        <HomeBottom
          copy={pageCopy.BOTTOM}
          themeMode={mode}
          onToggleTheme={toggleMode}
        />
      </Box>
    </>
  );
}
```

### Step 4: Wire Next.js Route Entrypoint
Expose the page from the Next.js router:
- **Pages Router (`pages/index.js` or `src/pages/index.js`)**:
  ```javascript
  import HomePage from "@page/home";

  export default HomePage;
  ```
- **App Router (`app/page.js` or `src/app/page.js`)**:
  Mark `"use client";` in `BASE/page/<PAGE_NAME>/index.js` (or keep server data fetching in `app/<route>/page.js` passing initial props into the client page shell).

### Step 5: Build & Test Handoff
1. Run `npm run build` and verify zero build or routing errors.
2. Invoke `javascript-gen-next-mui-material-test` ([javascript-gen-next-mui-material-test.md](./javascript-gen-next-mui-material-test.md)) to generate and execute automated tests covering the new screen, `div` sections, themes, and languages.

---

## 3. Verification Checklist

- [ ] Looked up and imported `BASE/core/global/content/index.json` (created minimal single-entry fallback JSON if missing).
- [ ] Page created/updated at `BASE/page/<PAGE_NAME>/index.js` and wired to Next.js route entrypoint (`pages/` or `app/`).
- [ ] Core business logic, state, language selection, and light/dark theme management handled at page level and passed cleanly to components.
- [ ] All required components exist under `BASE/page/components/<PAGE_NAME>/*`.
- [ ] `npm run build` succeeds cleanly and `javascript-gen-next-mui-material-test` is invoked next.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
