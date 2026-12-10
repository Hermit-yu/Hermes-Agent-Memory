# Replicating a reference design

When the user wants the UI to look like an existing site — a live demo, a competitor panel, a design-system page — the job is faithful capture, not original design. `frontend-design`'s "follow the brief exactly" clause governs: the reference pins down the visual direction, so reproduce it rather than restyle it.

## Procedure

1. **Capture the live render first.** Open the reference in a real browser at the target viewport. Screenshot the login page, the main/overview page, and every module page you must match. Do not skip this to "save time" — it is the whole basis of the work.
2. **Extract rendered values, not source tokens.** In the same browser session, read computed styles back via JS:
   - Design tokens from `getComputedStyle(document.documentElement).getPropertyValue('--brand')` and siblings (`--primary`, `--accent`, `--sidebar`, `--bg`, `--surface`, `--border`, `--text`, `--muted`, `--radius`).
   - Key chrome from the elements themselves: sidebar `backgroundColor` + `width`, the active nav item's `backgroundColor` + `color`, a card's background/border/radius/shadow, a primary button's background.
   - Log these as a token table. These numbers are the spec you build against.
3. **Capture structure.** Note the shell: sidebar vs top-nav, sidebar width, icon-left/text-right nav rows, active-item treatment (background, left accent bar, weight), where the logo sits, what the footer/user block holds, header eyebrow + title hierarchy.
4. **Rebuild in your own stack.** Apply the captured tokens and structure. Keep the target's own JS hooks and IDs intact if you are restyling an existing app — restyle the shell and component CSS, do not rewrite logic.
5. **Verify by reading numbers back, then by eye.** Re-open your build, read the same computed styles you captured in step 2, and compare value-for-value (sidebar bg, active item bg/color, `--brand`). Then screenshot side-by-side with the reference and eyeball the rest. Numbers prove the tokens landed; the screenshot catches layout and spacing the tokens do not.

## Pitfalls

- **Do NOT derive tokens from the reference's source `.css`/`.scss` theme file.** Theme files state *default* variable values; live demo sites override them at runtime (theme switcher, a `data-theme` attribute, higher-specificity rules). Building from source tokens produces a plausible-looking but wrong result — the exact failure mode is shipping a dark sidebar because the source default said dark while the demo renders light. Always trust the computed style of the rendered page.
- **Do not full-text search a large cloned reference repo while building.** Grep a single targeted directory (e.g. an icons folder) for the one SVG path you need. Broad recursive searches over a big tree burn the whole work session before you write a line.
- **Capture before you build, not after.** Reconstructing the reference from memory or from a first screenshot you did not interrogate guarantees a second round-trip once the user compares against the real thing.
- **Restyle the shell; keep the app's JS contract.** When reshaping an existing frontend to match a reference, preserve every element ID, class hook, and base-path handling the existing script depends on. A pixel-perfect shell that breaks navigation or data fetch is a failed replication.