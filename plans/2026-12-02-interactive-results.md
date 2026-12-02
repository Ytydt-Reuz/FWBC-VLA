# Interactive results

Implement the user's requested RAX-style hover emphasis in the existing four Table 2 charts. Keep all published rates, chart ordering, author affiliations, video, and paper files intact.

1. Replace ForceVLA in the two improvement statements with “the best baseline”; keep 40 percentage points / 40 pp and add a small inline trend icon.
2. Give exported SVG series stable identifiers. Progressively inline the same SVG assets, retaining static images if enhancement fails. Namespace SVG IDs when inlining.
3. Link method highlighting across all charts and the shared legend. Hover preserves the selected color and grays the other methods. Add compact value tooltips, keyboard legend access, and tap selection. Restore on exit / Escape.
4. Verify actual pointer, keyboard, touch, zero-bar, fallback, and responsive behavior in Chromium; recheck all 80 rates against Table 2 and existing site tests.
5. Package the website, commit the explicitly changed files, publish to the existing GitHub Pages repository, and verify deployed bytes and interaction.
