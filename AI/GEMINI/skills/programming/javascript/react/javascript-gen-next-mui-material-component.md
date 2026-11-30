---
name: javascript-gen-next-mui-material-component
description: Standards and workflow for building modular Next.js + MUI Material page-section components under BASE/page/components/<PAGE_NAME>/<PART_OF_THE_PAGE>/ using reusable templates and centralized translations.
---

# Next.js + MUI Material Component Skill

## 1. Overview & Purpose

This skill defines how to build and maintain **modular page-section components** in a Next.js + MUI Material JavaScript application.

Each component represents a distinct visual section or part of a specific page (e.g., `hero`, `navbar`, `carousel`, `bottom`) and lives under a deterministic path hierarchy so pages stay clean, declarative, and easy to test.

> [!IMPORTANT]
> **Four Mandatory Component Rules**:
> 1. **Strict Canonical Path**: Every page-section component **MUST** reside at:
>    - `BASE/page/components/<PAGE_NAME>/<PART_OF_THE_PAGE>/index.js`
>    - `BASE/page/components/<PAGE_NAME>/<PART_OF_THE_PAGE>/index.module.css` *(optional — create only when MUI `sx` / theme styling is insufficient)*
>    For example, the `bottom` section of the `home` page **MUST** live at `BASE/page/components/home/bottom/index.js` (and optionally `BASE/page/components/home/bottom/index.module.css`).
> 2. **Template-First Reuse**: Always inspect `BASE/core/templates/` before writing component markup. Whenever a reusable pattern fits (navbar, carousel, footer, modal, grid), consume or extend a template via `javascript-gen-next-mui-material-templates` instead of duplicating layout code.
> 3. **Zero Hardcoded Strings, Image Paths, or Core Business Logic**: Receive copy and image paths from `BASE/core/global/content/index.json` (via props from the parent page or `useLanguage`) and receive business callbacks (`onSubmit`, `onToggleTheme`, `onSelect`) as props from the parent page (`javascript-gen-next-mui-material-page`).
> 4. **Strict `.env` Prohibition**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.*`, `mcp_secrets.env`).

---

## 2. Component Generation Workflow

```mermaid
flowchart TD
    start(["Start: Page Section Component Requested"]) --> inspect["1. Inspect Page Spec, AI/Desing/, Content JSON & BASE/core/templates/"]
    inspect --> tpl_check{"Reusable Template Exists in BASE/core/templates/?"}
    tpl_check -->|"Missing Reusable Pattern"| create_tpl["2A. Create/Update Template via javascript-gen-next-mui-material-templates"]
    tpl_check -->|"Template Ready or Pure MUI Section"| build_comp
    create_tpl --> build_comp["3. Create BASE/page/components/PAGE_NAME/PART/index.js (+ .module.css if needed)"]
    build_comp --> wire_text["4. Bind Multi-Language Copy & Image Paths from content/index.json"]
    wire_text --> build["5. Run npm run build to Verify Component Compilation"]
    build --> finish(["End: Component Ready for Page Composition & Testing"])
```

### Step 1: Inspect Design, Templates & Content Keys
1. Confirm `<PAGE_NAME>` and `<PART_OF_THE_PAGE>` in lowercase kebab/snake naming matching project convention (e.g., `home` + `bottom`).
2. Inspect `AI/Desing/` and Stitch design specs for the target section.
3. Inspect `BASE/core/templates/` to identify reusable shells (e.g., `FooterTemplate`, `CarouselTemplate`, `NavbarTemplate`).
4. Inspect `BASE/core/global/content/index.json` for `<PAGE_NAME>.<PART_OF_THE_PAGE>` text and image keys; if keys are missing, coordinate with `javascript-gen-next-mui-material-text` (or accept safe defaults via props while keeping `index.json` as the source of truth).

### Step 2: Implement Component (`BASE/page/components/<PAGE_NAME>/<PART_OF_THE_PAGE>/index.js`)
Keep components focused on presentation, responsive MUI layout (`Box`, `Container`, `Grid`, `Stack`, `Typography`, `Button`), accessibility attributes (`aria-label`, semantic HTML elements), and deterministic `data-testid` attributes for testing.

Example (`BASE/page/components/home/bottom/index.js`):

```javascript
import React from "react";
import Box from "@mui/material/Box";
import Container from "@mui/material/Container";
import IconButton from "@mui/material/IconButton";
import Stack from "@mui/material/Stack";
import Typography from "@mui/material/Typography";
import Brightness4Icon from "@mui/icons-material/Brightness4";
import Brightness7Icon from "@mui/icons-material/Brightness7";
import styles from "./index.module.css";

/**
 * Bottom footer section for the Home page, rendering localized branding,
 * copyright notice, and theme toggle action passed from the page controller.
 * @param {object} props - Component props.
 * @param {object} [props.copy={}] - Translated section object from content/index.json.
 * @param {"light"|"dark"} [props.themeMode="light"] - Active application theme mode.
 * @param {Function} [props.onToggleTheme] - Callback triggered to switch light/dark theme.
 * @returns {JSX.Element} Rendered Home bottom section.
 */
export default function HomeBottom({ copy = {}, themeMode = "light", onToggleTheme }) {
  const footerData = copy.FOOTER || {};

  return (
    <Box
      component="footer"
      data-testid="home-bottom-section"
      className={styles.footerContainer}
      sx={{
        py: 4,
        mt: "auto",
        bgcolor: "background.paper",
        borderTop: 1,
        borderColor: "divider"
      }}
    >
      <Container maxWidth="lg">
        <Stack
          direction={{ xs: "column", sm: "row" }}
          spacing={2}
          alignItems="center"
          justifyContent="space-between"
        >
          {footerData.image_logo_path && (
            <Box
              component="img"
              src={footerData.image_logo_path}
              alt={footerData.image_logo_alt || ""}
              sx={{ height: 32, width: "auto" }}
            />
          )}

          <Typography variant="body2" color="text.secondary">
            {footerData.copyright || ""}
          </Typography>

          {onToggleTheme && (
            <IconButton
              aria-label={footerData.theme_toggle_label || "Toggle theme"}
              data-testid="home-bottom-theme-toggle"
              onClick={onToggleTheme}
              color="primary"
            >
              {themeMode === "dark" ? <Brightness7Icon /> : <Brightness4Icon />}
            </IconButton>
          )}
        </Stack>
      </Container>
    </Box>
  );
}
```

Optional `BASE/page/components/home/bottom/index.module.css` (only when CSS module rules are genuinely needed):

```css
.footerContainer {
  width: 100%;
  transition: border-color 0.2s ease, background-color 0.2s ease;
}
```

### Step 3: Template-Backed Section Example
When a section displays a carousel, navbar, or repeated card layout, pass card/image `div`s and translated props into a template from `BASE/core/templates/`:

```javascript
import React from "react";
import Box from "@mui/material/Box";
import Typography from "@mui/material/Typography";
import CarouselTemplate from "@core/templates/CarouselTemplate";

/**
 * Highlights carousel section for the Home page using CarouselTemplate.
 * @param {object} props - Component props.
 * @param {object} [props.copy={}] - Translated HIGHLIGHTS section from content/index.json.
 * @returns {JSX.Element} Rendered carousel section.
 */
export default function HomeHighlights({ copy = {} }) {
  const slides = Array.isArray(copy.ITEMS) ? copy.ITEMS : [];

  const slideElements = slides.map((item, idx) => (
    <div key={idx} data-testid={`home-highlight-card-${idx}`}>
      {item.image_path && (
        <Box
          component="img"
          src={item.image_path}
          alt={item.image_alt || item.title || ""}
          sx={{ width: "100%", height: 240, objectFit: "cover", display: "block" }}
        />
      )}
      <Box sx={{ p: 2 }}>
        <Typography variant="h6">{item.title}</Typography>
        <Typography variant="body2" color="text.secondary">
          {item.description}
        </Typography>
      </Box>
    </div>
  ));

  return (
    <Box component="section" data-testid="home-highlights-section" sx={{ py: 4 }}>
      <CarouselTemplate
        items={slideElements}
        behavior="manual"
        ariaLabel={copy.carousel_aria_label || "Highlights"}
        testId="home-highlights-carousel"
      />
    </Box>
  );
}
```

### Step 4: Build Verification
Run `npm run build` to verify the component, template imports, and optional CSS module compile without errors.

---

## 3. Verification Checklist

- [ ] Component placed strictly at `BASE/page/components/<PAGE_NAME>/<PART_OF_THE_PAGE>/index.js` (+ optional `index.module.css`).
- [ ] Inspected `BASE/core/templates/` and reused/created templates wherever applicable.
- [ ] Zero hardcoded user-facing strings or raw image paths; consumes `content/index.json` data and callbacks via props.
- [ ] Uses MUI Material components/tokens compatible with both `light` and `dark` themes.
- [ ] Includes JSDoc comments on component and helper functions, plus clear `data-testid` attributes.
- [ ] `npm run build` passes cleanly.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
