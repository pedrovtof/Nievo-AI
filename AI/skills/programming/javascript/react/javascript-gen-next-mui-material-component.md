---
name: javascript-gen-next-mui-material-component
description: "Modular Next.js + MUI page-section components under BASE/page/components/[[PAGE_NAME]]/[[PART_OF_THE_PAGE]]/index.js reusing BASE/core/templates/ and content/index.json."
---

# Next.js + MUI Material Component (`javascript-gen-next-mui-material-component`)

## Hard Rules
1. **Strict Canonical Path**: Every section component **must** live at `BASE/page/components/[[PAGE_NAME]]/[[PART_OF_THE_PAGE]]/index.js` (+ optional `index.module.css` only when `sx` is insufficient), e.g., `BASE/page/components/home/bottom/index.js`.
2. **Template-First Reuse**: Inspect `BASE/core/templates/` first; consume or create/extend templates via [templates](./javascript-gen-next-mui-material-templates.md) rather than duplicating layout code.
3. **Zero Hardcoded Copy, Image Paths, or Business Logic**: Receive localized `copy` slices (`content/index.json`) and action callbacks (`onToggleTheme`, `onSubmit`, etc.) as props from the parent page ([page](./javascript-gen-next-mui-material-page.md)).
4. **A11y, JSDoc, `data-testid` & Dual Theme**: Use MUI theme tokens (`background.paper`, `text.secondary`, `divider`) compatible with `light`/`dark`, semantic HTML, JSDoc, and `data-testid="[[page]]-[[part]]-section"`.
5. **Zero `.env` Reads**: Never read `.env*` or `mcp_secrets.env`.

---

## Execution Protocol

1. **Inspect**: Confirm lowercase `[[PAGE_NAME]]` & `[[PART_OF_THE_PAGE]]`, check `AI/Desing/`, Stitch specs, `BASE/core/templates/`, and `BASE/core/global/content/index.json` keys (coordinate with [text](./javascript-gen-next-mui-material-text.md) if missing).
2. **Implement `BASE/page/components/[[PAGE_NAME]]/[[PART_OF_THE_PAGE]]/index.js`**:
   ```javascript
   /**
    * Footer section for Home page consuming localized copy and theme callback.
    * @param {object} props
    * @param {object} [props.copy={}] - Section copy from content/index.json.
    * @param {"light"|"dark"} [props.themeMode="light"]
    * @param {Function} [props.onToggleTheme]
    */
   export default function HomeBottom({ copy = {}, themeMode = "light", onToggleTheme }) {
     const footer = copy.FOOTER || {};
     return (
       <Box component="footer" data-testid="home-bottom-section" sx={{ py: 4, mt: "auto", bgcolor: "background.paper", borderTop: 1, borderColor: "divider" }}>
         {/* Render footer.image_logo_path / footer.image_logo_alt, footer.copyright, and theme toggle button (`data-testid="home-bottom-theme-toggle"`) */}
       </Box>
     );
   }
   ```
   *(When rendering carousels/grids/navbars, map items into `<div key={idx} data-testid="...">` cards and pass them to `@core/templates/[[TemplateName]]`.)*
3. **Verify**: Run `npm run build` cleanly.
