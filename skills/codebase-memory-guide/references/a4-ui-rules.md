# Action A4 Web UI / CSS / Accessibility Checklist (Stack Addendum)

> Web frontend & CSS stack addendum loaded on demand by `coverage` (`references/scenarios/coverage.md`) when inspecting UI/CSS modules and by **Action A4** (`references/action-handoffs.md`). Non-frontend repositories skip this file. Always run graph denoising first so dead UI files are excluded from P0/P1 UI remediation.

## 1. Gamut, Polarity, Stepped Surfaces & Scroll Clearance
- Keep CSS colors within one palette gamut (avoid forbidden hues or raw utility gray/palette leaks like `bg-zinc-*` outside design tokens).
- Resolve `DESIGN.md` vs. code conflicts before editing CSS/DOM.
- Invert elevation polarity cleanly:
  - **Light mode**: higher elevation darker + shadow.
  - **Dark mode**: higher elevation lighter.
- Never nest rounded inner cards inside detail sections: use full-width stepped surfaces (slightly darker light-mode / slightly lighter dark-mode), hairline dividers, and explicit vertical spacing from adjacent action buttons.
- Set `:root` `scroll-padding-top` / `scroll-padding-bottom` to clear fixed shell bars.
- Verify both soft-gamut ceiling and WCAG AA floor (`>= 4.5:1` contrast, especially light `muted-foreground` / primary / destructive text).

## 2. CSS Scoping, Controls, Feedback Triad & Container Hierarchy
- Scope CSS selectors with direct-child (`>`) rather than bare descendant tags (`.scope span` / `div` / `button`) that bleed into UI primitives or Portals.
- Add `min-w-0` on `<fieldset>` and flex form wrappers to prevent mobile horizontal overflow.
- Use near-square radii for interactive buttons with border + shadow (light) or border + contrast (dark) and clear active states; reserve circle/pill for floating FABs/avatars, never on plain text.
- Minimize heavy outer rounded cards (prefer flat list + hairline dividers; merge per-state cards into unified state rows); use clean commercial sans-serif hierarchy without unrestrained heavy bold.
- Clamp floating dropdowns to trigger/viewport bounds.
- Use `<Select>` (with fallback option for legacy values) instead of free-text `<Input>` + sample `placeholder`s on finite standard sets (ISO currency, IANA time zone, locale).
- Open long-list row "View details" panels in a viewport `<Drawer>` / `<Dialog>` instead of rendering off-screen at page bottom.
- Standardize transient feedback on floating Toast (`showToast`), removing duplicate inline `role="status"` nodes.
- Pair `<details>` / `<summary>` triggers with rotating `ChevronDown`, reserving `ChevronRight` exclusively for sub-route navigation.
- Update both semantic icon and text label together on multi-state toggles, and allow backdrop blank-area clicks to dismiss full-screen media viewers.

## 3. Accessibility, Label Parity, DOM Depth & Dead CSS
- Require `aria-label` / `aria-labelledby` / associated `<label for>` on form input controls (`scan_ui_elements.py --include-inputs` / `--inputs-only`: flag missing accessible labels, placeholder-only inputs, and `<Input>` finite-set candidates), `aria-label` / state attributes on icon-only or multi-state toggles, `alt` on `<img>`, `role="dialog"` + `aria-modal` on modals/drawers, and keyboard/role handlers on clickable elements (including flagging async/`fetch` handlers attached directly to non-`<button>` carriers such as `<a>`/`<img>`/`<i>` via `scan_ui_elements.py` `non_button_async_gaps`).
- Check responsive layout rules (avoid rigid fixed `width:` without breakpoints).
- Verify 1:1 parity between `<Link>` / card entry labels and destination route meta / top-bar titles, and eliminate duplicated H1/nav titles or decorative microcopy.
- Audit excessive JSX/HTML wrapper nesting depth and unused CSS module classes / selectors (`dead CSS`).
