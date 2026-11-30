---
name: javascript-gen-next-mui-material-test
description: Standards and workflow for generating and executing Jest + React Testing Library frontend unit and integration tests covering screens, div sections, templates, multi-language copy, and light/dark themes.
---

# Next.js + MUI Material Test Generator Skill

## 1. Overview & Purpose

This skill defines the mandatory standards for creating and executing **unit and integration tests** for **Next.js + MUI Material** screens, `div`/section components, reusable templates, multi-language copy, and light/dark themes.

> [!CAUTION]
> **Three Mandatory Testing Gates**:
> 1. **Implementation Readiness Gate**: Verify that the target page (`BASE/page/<PAGE_NAME>/index.js`), section components (`BASE/page/components/<PAGE_NAME>/*`), and referenced templates (`BASE/core/templates/*`) exist and are implemented before generating tests. If any target artifact is missing, **STOP** and instruct the user/agent to complete `page`, `component`, or `templates` first.
> 2. **Screen, `div`/Section, Theme & Locale Coverage**: Every newly created or modified screen and every meaningful component/`div` container **MUST** have automated assertions covering rendered structure, translated text across locales (`pt-br` / `en-us`), image paths from `content/index.json`, template behaviors, interactive flows, and both `light` and `dark` MUI themes.
> 3. **Mandatory Execution & Green Pass**: You **MUST** run the test suite after writing or updating tests (`npm test` / `npx jest`), fix any broken test setup/mocks, and report the exact observed command output—never claim tests pass without executing them.

---

## 2. Test Generation & Execution Workflow

```mermaid
flowchart TD
    start(["Start: Target Page or Component Provided"]) --> locate["1. Locate Target Page, Components, Templates & Content JSON"]
    locate --> ready{"Target Page/Components Exist & Implemented?"}
    ready -->|"No"| stop(["STOP: Complete Page, Component or Template First"])
    ready -->|"Yes"| matrix["2. Enumerate Screens, Div Sections, Props, Themes & Locales"]
    matrix --> helper["3. Ensure renderWithProviders Helper (Theme + Language)"]
    helper --> write_tests["4. Create/Update Component, Template & Page Integration Tests"]
    write_tests --> run["5. Execute Jest + React Testing Library Suite"]
    run --> verify{"All Tests Pass with Zero Skips?"}
    verify -->|"No"| fix["Fix Failing Test Assertions, Mocks or Setup"]
    fix --> run
    verify -->|"Yes"| finish(["End: Frontend Test Suite Verified"])
```

### Step 1: Pre-Flight Readiness Verification
1. Inspect the target page (`BASE/page/<PAGE_NAME>/index.js`), its section components (`BASE/page/components/<PAGE_NAME>/*`), any used templates (`BASE/core/templates/*`), and `BASE/core/global/content/index.json`.
2. Verify `jest.config.js` and `jest.setup.js` exist (created during `javascript-gen-next-mui-material-setup`; scaffold them if missing).
3. If the target page or component does not exist yet, stop immediately and explain what must be created first.

### Step 2: Build the Frontend Coverage Matrix
For every new or modified screen, cover:
- **Screen & `div` / Section Structure**: verify root container (`data-testid="<page>-page-root"`), each major section (`data-testid="<page>-<part>-section"`), and template item `div`s render in the document without crashing.
- **Multi-Language Copy & Image Paths**: verify text from `BASE/core/global/content/index.json` renders for default locale (`pt-br`), switches cleanly to `en-us`, and renders `<img>` elements with expected `src` and `alt` attributes.
- **Templates & Behavioral Variants**: verify template props (e.g., `CarouselTemplate` advancing slides on next/prev click, rendering passed card `div`s, dot indicator selection, empty-array guard).
- **Light & Dark Themes**: verify rendering in both `"light"` and `"dark"` `ThemeModeProvider` states and toggling theme mode updates `data-theme-mode` / `document.documentElement.dataset.theme`.
- **Business Logic & Edge States**: simulate clicks, form inputs, mocked API/fetch success & error responses, and loading states using `@testing-library/user-event`.

### Step 3: Shared Test Provider Helper (`BASE/core/test-utils/renderWithProviders.js`)
Create a clean local helper wrapping MUI `ThemeModeProvider` and `LanguageProvider`:

```javascript
import React from "react";
import { render } from "@testing-library/react";
import { ThemeModeProvider } from "@core/theme";
import { LanguageProvider } from "@core/global/i18n/LanguageContext";

/**
 * Renders a React component wrapped with ThemeModeProvider and LanguageProvider.
 * @param {React.ReactElement} ui - Component or page element under test.
 * @param {object} [options={}] - Optional provider overrides.
 * @param {"light"|"dark"} [options.mode="light"] - Initial MUI theme mode.
 * @param {string} [options.locale="pt-br"] - Initial active language code.
 * @returns {object} React Testing Library render result.
 */
export function renderWithProviders(ui, { mode = "light", locale = "pt-br" } = {}) {
  window.localStorage.clear();

  return render(
    <ThemeModeProvider initialMode={mode}>
      <LanguageProvider initialLocale={locale}>{ui}</LanguageProvider>
    </ThemeModeProvider>
  );
}
```

### Step 4: Write Unit & Integration Tests
Place tests alongside modules or under a dedicated `__tests__/` tree matching the `BASE/page/` and `BASE/core/` structure (e.g., `BASE/page/home/index.test.js`, `BASE/page/components/home/bottom/index.test.js`, `BASE/core/templates/CarouselTemplate.test.js`).

Example page integration test (`BASE/page/home/index.test.js`):

```javascript
import React from "react";
import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import HomePage from "@page/home";
import { renderWithProviders } from "@core/test-utils/renderWithProviders";
import { translations } from "@core/global/content";

jest.mock("next/head", () => ({
  __esModule: true,
  default: ({ children }) => <>{children}</>
}));

describe("HomePage integration", () => {
  test("renders screen sections, Portuguese default text, and switches to English", async () => {
    const user = userEvent.setup();
    renderWithProviders(<HomePage />, { mode: "light", locale: "pt-br" });

    expect(screen.getByTestId("home-page-root")).toBeInTheDocument();
    expect(screen.getByTestId("home-hero-section")).toBeInTheDocument();
    expect(screen.getByTestId("home-bottom-section")).toBeInTheDocument();

    const ptHeader =
      translations["pt-br"].HOME?.HERO?.XTPO?.header ||
      translations["pt-br"].HOME?.MAIN?.SAMPLE?.header;
    expect(screen.getByText(ptHeader)).toBeInTheDocument();

    await user.click(screen.getByTestId("locale-switch-en-us"));

    const enHeader =
      translations["en-us"].HOME?.HERO?.XTPO?.header ||
      translations["en-us"].HOME?.MAIN?.SAMPLE?.header;
    expect(screen.getByText(enHeader)).toBeInTheDocument();
  });

  test("supports light and dark theme toggling", async () => {
    const user = userEvent.setup();
    renderWithProviders(<HomePage />, { mode: "light", locale: "pt-br" });

    const root = screen.getByTestId("home-page-root");
    expect(root).toHaveAttribute("data-theme-mode", "light");

    await user.click(screen.getByTestId("home-bottom-theme-toggle"));
    expect(root).toHaveAttribute("data-theme-mode", "dark");
  });
});
```

### Step 5: Execute Tests & Verify Clean Run
Run the targeted and full test suites with verbose output:

```bash
npm test -- --watchAll=false --verbose
```

Also verify the production build still passes cleanly (`npm run build`) after any test-helper or component adjustments.

**Strict `.env` Rule**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.development`, `.env.staging`, `.env.production`, `.env.*`, `mcp_secrets.env`); mock external API calls in tests and never embed real credentials or tokens in test fixtures.

---

## 3. Verification Checklist

- [ ] Target page, section components, and templates verified as implemented before generating tests.
- [ ] `renderWithProviders` wraps MUI `ThemeModeProvider` (`light`/`dark`) and `LanguageProvider` (`pt-br`/`en-us`).
- [ ] Tests cover every new/modified screen, section/`div` container, template behavior, image path, multi-language switch, and light/dark theme toggle.
- [ ] `npm test -- --watchAll=false --verbose` executed with zero failures and zero skipped tests.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero real secrets in test code.
