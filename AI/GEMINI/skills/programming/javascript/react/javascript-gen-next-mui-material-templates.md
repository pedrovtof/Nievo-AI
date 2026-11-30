---
name: javascript-gen-next-mui-material-templates
description: Standards and workflow for building reusable, parameterized UI templates (carousels, navbars, footers, grids) in BASE/core/templates/ from page designs.
---

# Next.js + MUI Material Templates Skill

## 1. Overview & Purpose

This skill defines how to design and implement **reusable, parameterized UI templates**—such as carousels, navbars, footers/bottom bars, card grids, and hero shells—stored canonically in:
- `BASE/core/templates/<TEMPLATE_NAME>.js`
- `BASE/core/templates/<TEMPLATE_NAME>.module.css` *(optional, only when layout/animation rules exceed clean MUI `sx` styling)*

Templates are derived from page designs (`AI/Desing/` and Stitch specifications) and accept **dynamic content, child `div`/card elements, and behavioral configuration props** so page-section components (`javascript-gen-next-mui-material-component`) can reuse them instead of duplicating layout code.

> [!IMPORTANT]
> **Four Mandatory Template Rules**:
> 1. **Canonical Location & Naming**: Place every template directly under `BASE/core/templates/<TEMPLATE_NAME>.js` (PascalCase filename, e.g., `CarouselTemplate.js`, `NavbarTemplate.js`, `FooterTemplate.js`) with an optional `BASE/core/templates/<TEMPLATE_NAME>.module.css`.
> 2. **Parameterized Design & Child Slots**: Templates **MUST** receive variable inputs—such as arrays of items or pre-built card/image `div` nodes, `renderItem`, behavioral flags (e.g., `variant`, `autoPlay`, `slidesPerView`, `loop`), and translated labels—so the same template supports multiple behaviors across pages.
> 3. **Theme-Aware & Text-Agnostic**: Style templates exclusively with MUI theme tokens (`theme.palette`, `theme.shape`, `sx`) and synchronized CSS variables from `globals.css` (`light` and `dark`). Never hardcode page copy or raw image paths inside a template.
> 4. **Strict `.env` Prohibition**: Never read standard project `.env` files (`.env`, `.env.local`, `.env.*`, `mcp_secrets.env`).

---

## 2. Template Creation Workflow

```mermaid
flowchart TD
    start(["Start: Reusable UI Pattern Needed"]) --> inspect["1. Inspect AI/Desing/, Stitch & Existing BASE/core/templates/"]
    inspect --> reuse{"Existing Template Can Support Variant via Props?"}
    reuse -->|"Yes"| extend["2A. Extend Existing Template with Optional Behavioral Props"]
    reuse -->|"No"| design["2B. Define Template Props, Behavior Variants & Slots"]
    extend --> css
    design --> css["3. Create/Update BASE/core/templates/TEMPLATE_NAME.js (+ .module.css)"]
    css --> build["4. Run npm run build to Verify Compilation"]
    build --> finish(["End: Reusable Template Ready for Components"])
```

### Step 1: Inspect Design & Existing Templates
1. Inspect `BASE/core/templates/` first to check whether a suitable template already exists and can be extended cleanly without breaking existing callers.
2. Read the design specification in `AI/Desing/` or Stitch exports to identify layout, spacing, responsive breakpoints, and interactive behaviors (e.g., carousel pagination/autoplay, sticky vs static navbar, multi-column vs compact footer).

### Step 2: Design Flexible Variants & Parameterization
Allow a template to support **multiple behaviors** via well-typed JSDoc props and sensible defaults:
- **Content / Element Injection**: accept `items` (data array) + `renderItem(item, index)`, or `children` containing card/image `div` elements.
- **Behavioral Variants**: e.g., `variant="slide" | "fade" | "grid"` or `variant="sticky" | "transparent"`, `autoPlay`, `intervalMs`, `itemsPerView`, `showIndicators`, `showArrows`.
- **Event Callbacks & Accessibility**: `onNavigate`, `onItemSelect`, `ariaLabel`, `previousLabel`, `nextLabel`, `testId`.

### Step 3: Implement Template Example (`BASE/core/templates/CarouselTemplate.js`)
Example showing a reusable carousel template receiving card/image `div` items and supporting multiple behaviors:

```javascript
import React, { useEffect, useState } from "react";
import Box from "@mui/material/Box";
import IconButton from "@mui/material/IconButton";
import Stack from "@mui/material/Stack";
import ChevronLeftIcon from "@mui/icons-material/ChevronLeft";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import styles from "./CarouselTemplate.module.css";

/**
 * Reusable carousel template supporting slide/grid display, optional autoplay,
 * and custom card/image div elements passed via items or renderItem.
 * @param {object} props - Template configuration props.
 * @param {Array<object|React.ReactNode>} [props.items=[]] - Cards, image elements, or data objects to display.
 * @param {Function} [props.renderItem] - Optional renderer receiving (item, index) and returning JSX.
 * @param {"manual"|"autoplay"} [props.behavior="manual"] - Controls automatic slide advancement.
 * @param {number} [props.intervalMs=5000] - Autoplay interval in milliseconds.
 * @param {boolean} [props.loop=true] - Whether navigation wraps around at boundaries.
 * @param {boolean} [props.showArrows=true] - Whether previous/next arrow buttons render.
 * @param {boolean} [props.showDots=true] - Whether slide indicator dots render.
 * @param {string} [props.ariaLabel="Carousel"] - Accessible region label from translations.
 * @param {string} [props.previousLabel="Previous"] - Accessible label for previous button.
 * @param {string} [props.nextLabel="Next"] - Accessible label for next button.
 * @param {string} [props.testId="carousel-template"] - Root data-testid attribute.
 * @returns {JSX.Element|null} Rendered carousel shell or null when items are empty.
 */
export default function CarouselTemplate({
  items = [],
  renderItem,
  behavior = "manual",
  intervalMs = 5000,
  loop = true,
  showArrows = true,
  showDots = true,
  ariaLabel = "Carousel",
  previousLabel = "Previous",
  nextLabel = "Next",
  testId = "carousel-template"
}) {
  const [activeIndex, setActiveIndex] = useState(0);
  const total = items.length;

  useEffect(() => {
    if (behavior !== "autoplay" || total <= 1) return undefined;
    const timer = setInterval(() => {
      setActiveIndex((prev) => (prev + 1 < total ? prev + 1 : loop ? 0 : prev));
    }, intervalMs);
    return () => clearInterval(timer);
  }, [behavior, intervalMs, loop, total]);

  if (total === 0) return null;

  const handlePrev = () => {
    setActiveIndex((prev) => (prev > 0 ? prev - 1 : loop ? total - 1 : 0));
  };

  const handleNext = () => {
    setActiveIndex((prev) => (prev + 1 < total ? prev + 1 : loop ? 0 : prev));
  };

  return (
    <Box
      component="section"
      role="region"
      aria-label={ariaLabel}
      data-testid={testId}
      className={styles.wrapper}
      sx={{
        position: "relative",
        width: "100%",
        overflow: "hidden",
        borderRadius: 2,
        bgcolor: "background.paper",
        border: 1,
        borderColor: "divider"
      }}
    >
      <Box className={styles.viewport} data-testid={`${testId}-slide-${activeIndex}`}>
        {renderItem ? renderItem(items[activeIndex], activeIndex) : items[activeIndex]}
      </Box>

      {showArrows && total > 1 && (
        <Stack
          direction="row"
          justifyContent="space-between"
          className={styles.controls}
        >
          <IconButton aria-label={previousLabel} onClick={handlePrev} color="primary">
            <ChevronLeftIcon />
          </IconButton>
          <IconButton aria-label={nextLabel} onClick={handleNext} color="primary">
            <ChevronRightIcon />
          </IconButton>
        </Stack>
      )}

      {showDots && total > 1 && (
        <Stack direction="row" spacing={1} justifyContent="center" sx={{ py: 1.5 }}>
          {items.map((_, index) => (
            <Box
              key={index}
              component="button"
              type="button"
              aria-label={`${ariaLabel} ${index + 1}`}
              onClick={() => setActiveIndex(index)}
              sx={{
                width: 10,
                height: 10,
                borderRadius: "50%",
                border: "none",
                cursor: "pointer",
                bgcolor: index === activeIndex ? "primary.main" : "divider"
              }}
            />
          ))}
        </Stack>
      )}
    </Box>
  );
}
```

Optional companion `BASE/core/templates/CarouselTemplate.module.css`:

```css
.wrapper {
  display: flex;
  flex-direction: column;
}

.viewport {
  width: 100%;
  min-height: 200px;
}

.controls {
  position: absolute;
  top: 50%;
  left: 8px;
  right: 8px;
  transform: translateY(-50%);
  pointer-events: none;
}

.controls button {
  pointer-events: auto;
  background-color: var(--bg-paper);
}
```

### Step 4: Build Verification
Run `npm run build` to ensure the template and any CSS module compile cleanly.

---

## 3. Verification Checklist

- [ ] Template saved strictly under `BASE/core/templates/<TEMPLATE_NAME>.js` (plus optional `<TEMPLATE_NAME>.module.css`).
- [ ] Template accepts dynamic content (`items` / card `div`s / `renderItem` / `children`) and behavior variant props with JSDoc documentation.
- [ ] Zero hardcoded business logic, copy, or raw image paths inside the template.
- [ ] Uses MUI theme tokens and CSS variables compatible with both `light` and `dark` modes.
- [ ] `npm run build` passes cleanly.
- [ ] Zero `.env` / `.env.*` / `mcp_secrets.env` files read and zero hardcoded secrets.
