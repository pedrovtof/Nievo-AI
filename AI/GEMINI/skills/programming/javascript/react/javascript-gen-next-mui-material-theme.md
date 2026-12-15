---
name: javascript-gen-next-mui-material-theme
description: Build dual light and dark MUI Material themes and synchronized BASE/core/theme/globals.css from Google Stitch designs and AI/Desing/, deriving opposite-mode palettes when needed.
---

# Next.js + MUI Material Theme (`javascript-gen-next-mui-material-theme`)

## Hard Rules
1. **Dual Light & Dark Always Required**: Always generate both `lightTheme.js` and `darkTheme.js`, synchronized CSS custom properties in `BASE/core/theme/globals.css`, and `ThemeModeProvider` / `useThemeMode` in `BASE/core/theme/index.js`.
2. **Opposite-Mode Color Synthesis**: If Stitch provides only Light or only Dark, keep **all non-color tokens identical** (`fontFamily`, `typography`, `spacing`, `borderRadius`, component padding/shape) and derive only a WCAG AA-compliant (`>= 4.5:1`) opposite palette (`background`, `paper`, `text`, `primary`, `secondary`, `divider`, `action`), documenting in the file header which mode was derived.
3. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Inspect Inputs**: Inspect Stitch exports/MCP screens and `AI/Desing/` (ask user if missing) to extract palette, typography (`h1`–`h6`, `body`), spacing, `borderRadius`, elevations, and `MuiButton`/`MuiCard`/`MuiTextField`/`MuiAppBar`/`MuiChip`/`MuiPaper` rules.
2. **Opposite-Mode Derivation Rules** (when single-mode input):
   - **Light -> Dark**: deep neutral surfaces (`#0B0F17` default, `#131A26` paper), light inks (`#F1F5F9` primary, `#94A3B8` secondary), softened accents (`200`/`300` tonal range), subtle divider (`rgba(255,255,255,0.12)`).
   - **Dark -> Light**: light neutrals (`#F8FAFC` default, `#FFFFFF` paper), dark inks (`#0F172A` primary, `#475569` secondary), deeper accents (`600`/`700` tonal range), divider (`rgba(15,23,42,0.12)`).
3. **Sync `BASE/core/theme/globals.css`**: Define matching CSS variables (`--bg-default`, `--bg-paper`, `--text-primary`, `--text-secondary`, `--brand-primary`, `--brand-secondary`, `--border-subtle`, `--radius-md`) under `:root, [data-theme="light"]` and `[data-theme="dark"]`, plus clean `html, body` and `box-sizing: border-box` resets.
4. **Create Modular Theme Files** (`BASE/core/theme/`):
   - `typography.js` (`typographyTokens`)
   - `components.js` (`buildComponentOverrides(mode)`)
   - `lightTheme.js` & `darkTheme.js` (`createTheme({ palette: { mode, ... }, shape, typography, components })`)
5. **Create `ThemeModeProvider` & `useThemeMode`** (`BASE/core/theme/index.js`):
   - Support `initialMode = "light"`, persist via `localStorage` (`"nievo_theme_mode"`), sync `document.documentElement.setAttribute("data-theme", mode)`, wrap children in `<ThemeProvider theme={activeTheme}><CssBaseline />{children}</ThemeProvider>`, export `{ mode, setMode, toggleMode, theme }`, `lightTheme`, `darkTheme`, and `useThemeMode()` (with JSDoc).
6. **Verify**: Run `npm run build` cleanly.
