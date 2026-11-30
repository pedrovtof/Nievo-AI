---
name: javascript-gen-next-mui-material-text
description: Standards and interactive workflow for managing multi-language page text content in isolated JSON files and controlling project image paths under BASE/core/public/images/.
---

# Next.js + MUI Material Text & Image Content Skill

## 1. Overview & Purpose

This skill manages all **human-facing page text** and **image path references** in a centralized, multi-language, isolated JSON store so components, templates, and pages never hardcode copy or scatter asset paths.

It governs two canonical locations:
- **Isolated Text & Image Registry**: `BASE/core/global/content/index.json` (plus `BASE/core/global/content/index.js` exporting `translations` and lookup helpers integrated with `setup`'s `LanguageProvider`).
- **Managed Image Assets Folder**: `BASE/core/public/images/`.

> [!IMPORTANT]
> **Four Non-Negotiable Content Rules**:
> 1. **Always Ask for Target Languages (Default `pt-br` & `en-us`)**: Before generating or expanding `index.json`, always ask the user which languages must be supported, keeping **Portuguese (`pt-br`)** and **English (`en-us`)** as the mandatory default baseline unless the user explicitly specifies otherwise.
> 2. **Strict Isolated JSON + Nested Key Hierarchy**: All copy and image path entries live in `BASE/core/global/content/index.json` as **valid pure JSON** structured as `<locale> -> <PAGE_NAME> -> <COMPONENT_NAME> -> <SECTION_KEY>`, imported and re-exported as `export const translations` by `BASE/core/global/content/index.js`.
> 3. **Centralized Image Path Governance**: Every image displayed in pages, components, or templates must reside inside `BASE/core/public/images/` and have its path registered inside `BASE/core/global/content/index.json` (e.g., `"image_1_path": "/images/hero-banner.webp"`).
> 4. **Minimal Empty-Fallback Compatibility & `.env` Prohibition**: If a page is generated before `index.json` exists, the page skill may scaffold a minimal valid single-entry JSON so the app loads and tests pass; this skill then populates the full multi-language copy. Never read standard project `.env` files (`.env`, `.env.local`, `.env.*`, `mcp_secrets.env`).

---

## 2. Content & Image Management Workflow

```mermaid
flowchart TD
    start(["Start: Manage Page Text & Images"]) --> ask_lang[/"1. Ask User Which Languages to Support (Default: pt-br & en-us)"/]
    ask_lang --> inspect["2. Inspect BASE/core/global/content/index.json & BASE/core/public/images/"]
    inspect --> exists{"index.json Exists?"}
    exists -->|"No"| init["3A. Create Isolated index.json + index.js Export Wrapper"]
    exists -->|"Yes"| merge["3B. Merge New Page/Component Keys Without Removing Existing Copy"]
    init --> images
    merge --> images["4. Place/Verify Images in BASE/core/public/images/ & Register Paths"]
    images --> parity["5. Validate JSON Syntax & Full Key Parity Across All Locales"]
    parity --> verify["6. Verify Integration via Page Build / Tests"]
    verify --> finish(["End: Multi-Language Content & Image Registry Updated"])
```

### Step 1: Confirm Target Languages
Ask the user:
- Which languages should be generated/updated?
- Which language is the **primary default** (`pt-br` by default; `en-us` always included alongside `pt-br` as standard dual baseline, plus any additional locale like `es-es`).

Confirm that `BASE/core/global/i18n/LanguageContext.js` (created by `javascript-gen-next-mui-material-setup`) points `DEFAULT_LOCALE` to the user's chosen primary default language.

### Step 2: Inspect Existing Content & Images
1. Read `BASE/core/global/content/index.json` (if present) and `BASE/core/global/content/index.js`.
2. List `BASE/core/public/images/` to verify existing asset filenames and prevent duplicate or broken image paths.
3. Inspect the target page/component structure (`BASE/page/<PAGE_NAME>/` and `BASE/page/components/<PAGE_NAME>/`) and `AI/Desing/` copy specifications.

### Step 3: Enforce Canonical JSON Schema & `translations` Export
Maintain **pure valid JSON** inside `BASE/core/global/content/index.json` following the exact nested structure (`<locale> -> <PAGE_NAME> -> <COMPONENT_NAME> -> <SECTION_KEY>`):

```json
{
  "pt-br": {
    "HOME": {
      "HERO": {
        "XTPO": {
          "header": "Soluções inteligentes para seu negócio",
          "subheader": "Plataforma integrada com Next.js e Material UI",
          "cta_label": "Começar agora",
          "image_1_path": "/images/home/hero-banner.png",
          "image_1_alt": "Banner principal da plataforma"
        }
      },
      "BOTTOM": {
        "FOOTER": {
          "copyright": "© 2026 Nievo. Todos os direitos reservados.",
          "image_logo_path": "/images/shared/logo-light.svg"
        }
      }
    }
  },
  "en-us": {
    "HOME": {
      "HERO": {
        "XTPO": {
          "header": "Smart solutions for your business",
          "subheader": "Integrated platform powered by Next.js and Material UI",
          "cta_label": "Get started",
          "image_1_path": "/images/home/hero-banner.png",
          "image_1_alt": "Main platform banner"
        }
      },
      "BOTTOM": {
        "FOOTER": {
          "copyright": "© 2026 Nievo. All rights reserved.",
          "image_logo_path": "/images/shared/logo-light.svg"
        }
      }
    }
  }
}
```

Ensure `BASE/core/global/content/index.js` imports the JSON file and exposes `translations`:

```javascript
import contentData from "./index.json";

export const DEFAULT_LOCALE = "pt-br";
export const SUPPORTED_LOCALES = Object.keys(contentData);

/**
 * Isolated multi-language translation and image-path dictionary.
 */
export const translations = contentData;

/**
 * Resolves translations for a specific locale, falling back to DEFAULT_LOCALE.
 * @param {string} locale - Active user locale code.
 * @returns {object} Locale dictionary object.
 */
export function getTranslationsByLocale(locale) {
  return translations[locale] || translations[DEFAULT_LOCALE] || {};
}
```

> [!NOTE]
> **Minimal Bootstrap Rule**: When `javascript-gen-next-mui-material-page` loads a page and `BASE/core/global/content/index.json` does not exist yet, it creates a minimal single-entry valid JSON template so the page loads and tests cleanly. Running this skill afterwards expands that skeleton with full production translations and image paths.

### Step 4: Control Image Paths in `BASE/core/public/images/`
1. Store all static image assets inside `BASE/core/public/images/<page_or_shared>/` (e.g., `BASE/core/public/images/home/hero-banner.png`).
2. Always pair each `*_path` key with an accessible `*_alt` text key in every language.
3. Verify that every `*_path` value referenced in `index.json` corresponds to an actual file in `BASE/core/public/images/` (and is reachable by Next.js under `/images/...`), or flag missing assets clearly to the user.

### Step 5: Validate JSON & Multi-Language Key Parity
Run a quick Node validation check to guarantee valid JSON syntax and identical key paths across all configured languages (`pt-br`, `en-us`, etc.):

```bash
node -e '
const fs = require("fs");
const data = JSON.parse(fs.readFileSync("src/core/global/content/index.json", "utf8"));
const locales = Object.keys(data);
if (!locales.includes("pt-br") || !locales.includes("en-us")) {
  throw new Error("Missing default pt-br or en-us locale.");
}
const flatten = (obj, prefix = "") => Object.entries(obj).flatMap(([k, v]) =>
  v && typeof v === "object" && !Array.isArray(v) ? flatten(v, `${prefix}${k}.`) : [`${prefix}${k}`]
);
const baseKeys = flatten(data[locales[0]]).sort();
for (const loc of locales.slice(1)) {
  const keys = flatten(data[loc]).sort();
  if (JSON.stringify(baseKeys) !== JSON.stringify(keys)) {
    throw new Error(`Key mismatch between ${locales[0]} and ${loc}`);
  }
}
console.log("Content JSON valid and keys synchronized across:", locales.join(", "));
'
```

*(Adjust `src/core/global/content/index.json` to the project's actual `BASE` path.)*

---

## 3. Verification Checklist

- [ ] Asked user which languages to support, keeping `pt-br` and `en-us` as default baseline.
- [ ] All page copy and image paths stored strictly inside `BASE/core/global/content/index.json` (pure valid JSON) and re-exported via `BASE/core/global/content/index.js` (`export const translations`).
- [ ] Nested structure follows `<locale>.<PAGE_NAME>.<COMPONENT_NAME>.<SECTION_KEY>`.
- [ ] Every image asset is tracked inside `BASE/core/public/images/` and paired with localized `*_alt` descriptions.
- [ ] JSON syntax and cross-locale key parity validated cleanly.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
