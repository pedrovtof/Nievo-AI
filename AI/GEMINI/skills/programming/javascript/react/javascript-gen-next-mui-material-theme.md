---
name: javascript-gen-next-mui-material-theme
description: Standards and workflow for building dual light and dark MUI Material themes and synchronized global CSS files from Google Stitch designs and AI/Desing references.
---

# Next.js + MUI Material Theme Skill

## 1. Overview & Purpose

This skill defines the workflow and standards for creating and maintaining the **complete visual design system** of a Next.js + MUI Material JavaScript application—covering MUI theme objects, typography, component overrides, and global `.css` files—based on **Google Stitch design artifacts** provided by the user and project references in `AI/Desing/`.

> [!IMPORTANT]
> **Three Mandatory Theme Rules**:
> 1. **Dual Light & Dark Modes Always Required**: This skill **MUST ALWAYS** produce **both** a `light` theme and a `dark` theme (`lightTheme.js`, `darkTheme.js`, synchronized CSS variables in `globals.css`, and `ThemeModeProvider` / `useThemeMode`), never only a single mode.
> 2. **Automatic Opposite-Mode Color Synthesis**: If the user supplies Stitch designs for **only one mode** (e.g., only Light or only Dark), preserve every layout rule, typography scale, spacing unit, border radius, elevation, and component rule verbatim, and generate the missing opposite theme by deriving only a cohesive, WCAG AA-compliant color palette (`background`, `paper`, `text`, `primary`, `secondary`, `divider`, `action`).
> 3. **Strict `.env` Prohibition**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`); inspect only `.env-example`, `.env.example`, or `env-example.txt` templates if ever needed.

---

## 2. Theme Generation Workflow

```mermaid
flowchart TD
    start(["Start: Stitch Design & Visual Requirements"]) --> inspect["1. Inspect Stitch Files, Stitch MCP Output & AI/Desing/"]
    inspect --> modes{"Both Light & Dark Designs Provided?"}
    modes -->|"Both Provided"| extract_both["2A. Extract Exact Light & Dark Tokens from Stitch"]
    modes -->|"Only One Mode Provided"| extract_one["2B. Extract Provided Palette & Synthesize Opposite Mode Colors"]
    modes -->|"No Design Provided"| ask[/"Ask User for Stitch Export, Link or AI/Desing Path"/]
    ask --> inspect
    extract_both --> css["3. Update BASE/core/theme/globals.css Variables & Reset Rules"]
    extract_one --> css
    css --> tokens["4. Create typography.js, components.js, lightTheme.js & darkTheme.js"]
    tokens --> provider["5. Create/Update BASE/core/theme/index.js (ThemeModeProvider)"]
    provider --> build["6. Run npm run build to Verify Styles & Theme Compilation"]
    build --> finish(["End: Light & Dark Design System Ready"])
```

### Step 1: Inspect Stitch Design Inputs & `AI/Desing/`
1. Inspect any Stitch artifacts supplied by the user (HTML/CSS exports, design tokens JSON, screenshots, or Stitch MCP screen metadata) and read `AI/Desing/` per [Rules.md](../../../../Rules.md).
2. Extract concrete design tokens:
   - **Color Palette**: primary, secondary, error, warning, info, success, background default/paper, surface variants, primary/secondary text, borders/dividers.
   - **Typography**: font families, font weights, heading scale (`h1`–`h6`), body sizes, line heights, letter spacing.
   - **Shape & Spacing**: base spacing unit, border radii (`borderRadius`, pill buttons, card rounding), shadows/elevations.
   - **Component Visual Rules**: `MuiButton`, `MuiCard`, `MuiTextField`, `MuiAppBar`, `MuiChip`, `MuiPaper`.

### Step 2: Handle Single-Theme Stitch Input (Opposite-Mode Derivation)
When the user provides **only Light** or **only Dark** Stitch designs:
- Keep **all non-color design tokens identical** across both modes (`fontFamily`, `typography` scale, `spacing`, `borderRadius`, `MuiButton` padding/shape, `MuiCard` layout rules).
- Derive the opposite mode strictly by adapting surface, text, divider, and accent contrast:
  - **Light -> Dark derivation**: map light canvas (`#FFFFFF` / `#F8FAFC`) to deep neutral surfaces (`#0B0F17` default, `#131A26` paper), invert text hierarchy to high-contrast light inks (`#F1F5F9` primary, `#94A3B8` secondary), soften saturated primary/secondary accents slightly (`200`/`300` tonal range) to avoid visual vibration on dark backgrounds, and keep dividers subtle (`rgba(255, 255, 255, 0.12)`).
  - **Dark -> Light derivation**: map dark surfaces to clean light neutrals (`#F8FAFC` default, `#FFFFFF` paper), use rich dark text (`#0F172A` primary, `#475569` secondary), deepen primary/secondary accents slightly (`600`/`700` tonal range) to maintain >= 4.5:1 contrast, and use crisp light dividers (`rgba(15, 23, 42, 0.12)`).
- Explicitly document in the theme file header which mode came directly from Stitch and which mode was derived.

### Step 3: Synchronize Global `.css` Files (`BASE/core/theme/globals.css`)
Edit/create `BASE/core/theme/globals.css` (and remove any conflicting boilerplate styles) so CSS modules in `templates/` and `components/` share the exact same design tokens via CSS custom properties under `[data-theme="light"]` and `[data-theme="dark"]`:

```css
/* Synchronized global design tokens for Light and Dark modes */
:root,
[data-theme="light"] {
  --bg-default: #f8fafc;
  --bg-paper: #ffffff;
  --text-primary: #0f172a;
  --text-secondary: #475569;
  --brand-primary: #2563eb;
  --brand-secondary: #7c3aed;
  --border-subtle: rgba(15, 23, 42, 0.12);
  --radius-md: 12px;
}

[data-theme="dark"] {
  --bg-default: #0b0f17;
  --bg-paper: #131a26;
  --text-primary: #f1f5f9;
  --text-secondary: #94a3b8;
  --brand-primary: #60a5fa;
  --brand-secondary: #a78bfa;
  --border-subtle: rgba(255, 255, 255, 0.12);
  --radius-md: 12px;
}

html,
body {
  margin: 0;
  padding: 0;
  background-color: var(--bg-default);
  color: var(--text-primary);
  transition: background-color 0.2s ease, color 0.2s ease;
}

* {
  box-sizing: border-box;
}
```

### Step 4: Create Modular MUI Theme Files
Create clean, well-documented JavaScript files under `BASE/core/theme/`:
1. **`BASE/core/theme/typography.js`**: Shared typography hierarchy extracted from Stitch.
2. **`BASE/core/theme/components.js`**: Shared MUI component overrides (`styleOverrides`, `defaultProps`) referencing theme palette tokens cleanly so they adapt automatically to `light` and `dark`.
3. **`BASE/core/theme/lightTheme.js`** and **`BASE/core/theme/darkTheme.js`**:
   ```javascript
   import { createTheme } from "@mui/material/styles";
   import { typographyTokens } from "./typography";
   import { buildComponentOverrides } from "./components";

   /**
    * Light MUI theme matching Stitch design tokens.
    */
   export const lightTheme = createTheme({
     palette: {
       mode: "light",
       primary: { main: "#2563EB" },
       secondary: { main: "#7C3AED" },
       background: { default: "#F8FAFC", paper: "#FFFFFF" },
       text: { primary: "#0F172A", secondary: "#475569" },
       divider: "rgba(15, 23, 42, 0.12)"
     },
     shape: { borderRadius: 12 },
     typography: typographyTokens,
     components: buildComponentOverrides("light")
   });
   ```

### Step 5: Create `ThemeModeProvider` & `useThemeMode` (`BASE/core/theme/index.js`)
Expose both themes and a clean context/hook so pages (`javascript-gen-next-mui-material-page`) and tests (`javascript-gen-next-mui-material-test`) can inspect and toggle themes effortlessly:

```javascript
import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { ThemeProvider } from "@mui/material/styles";
import CssBaseline from "@mui/material/CssBaseline";
import { lightTheme } from "./lightTheme";
import { darkTheme } from "./darkTheme";

const THEME_STORAGE_KEY = "nievo_theme_mode";
const ThemeModeContext = createContext(null);

/**
 * Provides dual Light/Dark MUI theme state and synchronizes the document data-theme attribute.
 * @param {object} props - Component props.
 * @param {React.ReactNode} props.children - Application subtree.
 * @param {"light"|"dark"} [props.initialMode="light"] - Optional initial theme mode for SSR or tests.
 * @returns {JSX.Element} ThemeModeContext and MUI ThemeProvider wrapper.
 */
export function ThemeModeProvider({ children, initialMode = "light" }) {
  const [mode, setModeState] = useState(initialMode === "dark" ? "dark" : "light");

  useEffect(() => {
    if (typeof window === "undefined") return;
    const saved = window.localStorage.getItem(THEME_STORAGE_KEY);
    if (saved === "light" || saved === "dark") {
      setModeState(saved);
    }
  }, []);

  useEffect(() => {
    if (typeof document !== "undefined") {
      document.documentElement.setAttribute("data-theme", mode);
    }
  }, [mode]);

  const setMode = (nextMode) => {
    if (nextMode !== "light" && nextMode !== "dark") return;
    setModeState(nextMode);
    if (typeof window !== "undefined") {
      window.localStorage.setItem(THEME_STORAGE_KEY, nextMode);
    }
  };

  const toggleMode = () => setMode(mode === "light" ? "dark" : "light");
  const activeTheme = useMemo(() => (mode === "dark" ? darkTheme : lightTheme), [mode]);

  const value = useMemo(
    () => ({ mode, setMode, toggleMode, theme: activeTheme }),
    [mode, activeTheme]
  );

  return (
    <ThemeModeContext.Provider value={value}>
      <ThemeProvider theme={activeTheme}>
        <CssBaseline />
        {children}
      </ThemeProvider>
    </ThemeModeContext.Provider>
  );
}

/**
 * Hook returning current theme mode, toggle handler, explicit mode setter, and MUI theme object.
 * @returns {{ mode: "light"|"dark", setMode: Function, toggleMode: Function, theme: object }} Theme context state.
 */
export function useThemeMode() {
  const context = useContext(ThemeModeContext);
  if (!context) {
    throw new Error("useThemeMode must be used within a ThemeModeProvider.");
  }
  return context;
}

export { lightTheme, darkTheme };
```

### Step 6: Build Verification
Run `npm run build` to confirm all theme modules and global CSS files compile cleanly without SSR or CSS import errors.

---

## 3. Verification Checklist

- [ ] Inspected Stitch design artifacts and `AI/Desing/` before defining tokens.
- [ ] Both `lightTheme.js` and `darkTheme.js` generated; if only one mode was supplied by Stitch, opposite mode keeps identical layout/typography rules and derives only WCAG AA-compliant colors.
- [ ] `BASE/core/theme/globals.css` updated with synchronized `[data-theme="light"]` and `[data-theme="dark"]` CSS custom properties.
- [ ] `ThemeModeProvider` and `useThemeMode` exported from `BASE/core/theme/index.js` and wired into root `_app.js`.
- [ ] `npm run build` passes cleanly.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
