---
name: javascript-gen-next-mui-material-templates
description: Reusable, parameterized UI templates (carousels, navbars, footers, grids) in BASE/core/templates/ with dynamic div/card slots, behavior variants, and light/dark theme tokens.
---

# Next.js + MUI Material Templates (`javascript-gen-next-mui-material-templates`)

## Hard Rules
1. **Canonical Path**: `BASE/core/templates/[[TEMPLATE_NAME]].js` (PascalCase, e.g., `CarouselTemplate.js`, `NavbarTemplate.js`, `FooterTemplate.js`) + optional `[[TEMPLATE_NAME]].module.css` (only when layout/animation exceeds MUI `sx`).
2. **Reuse/Extend First**: Inspect `BASE/core/templates/` before creating a new template; extend existing templates via optional props when compatible.
3. **Parameterized Slots & Behaviors**: Accept dynamic `items` + `renderItem(item, index)` or `children` (card/image `div`s), behavioral flags (`variant`, `behavior="manual"|"autoplay"`, `intervalMs`, `loop`, `showArrows`, `showDots`), callbacks, `ariaLabel` props, and `testId`, with full JSDoc.
4. **Theme-Aware & Copy-Agnostic**: Use MUI theme tokens (`theme.palette`, `sx`) and `globals.css` vars (`light`/`dark`). Zero hardcoded page copy or raw image paths.
5. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Inspect** `BASE/core/templates/`, `AI/Desing/`, and Stitch specs to map variants, breakpoints, and interactions.
2. **Implement `BASE/core/templates/[[TEMPLATE_NAME]].js`**:
   ```javascript
   /**
    * Reusable carousel template supporting manual/autoplay and custom card/image div slots.
    * @param {object} props
    * @param {Array<object|React.ReactNode>} [props.items=[]]
    * @param {Function} [props.renderItem]
    * @param {"manual"|"autoplay"} [props.behavior="manual"]
    * @param {number} [props.intervalMs=5000]
    * @param {boolean} [props.loop=true]
    * @param {boolean} [props.showArrows=true]
    * @param {boolean} [props.showDots=true]
    * @param {string} [props.ariaLabel="Carousel"]
    * @param {string} [props.previousLabel="Previous"]
    * @param {string} [props.nextLabel="Next"]
    * @param {string} [props.testId="carousel-template"]
    */
   export default function CarouselTemplate({
     items = [], renderItem, behavior = "manual", intervalMs = 5000,
     loop = true, showArrows = true, showDots = true,
     ariaLabel = "Carousel", previousLabel = "Previous", nextLabel = "Next",
     testId = "carousel-template"
   }) {
     // Manage activeIndex + optional autoplay interval; return null if items.length === 0;
     // render region (`data-testid={testId}`), viewport (`data-testid={`${testId}-slide-${activeIndex}`}`),
     // renderItem ? renderItem(items[activeIndex], activeIndex) : items[activeIndex], arrows & dots.
   }
   ```
3. **Verify**: Run `npm run build` cleanly.
