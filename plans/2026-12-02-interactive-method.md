# Interactive Method figure

Goal: add module and arrow hover emphasis to the original paper framework, with two concise English sentences explaining each selection.

Keep the original `framework.webp` pixels and all other website sections. A transparent SVG interaction layer uses a mask to restore original colors in selected regions above a grayscale base image. Nodes highlight their incident connections; connections highlight both endpoint nodes. Explanations live below the figure, avoiding obstruction of its dense labels. Keyboard focus, Escape and touch selection mirror the chart interaction. Small screens can scroll the diagram horizontally.

Implementation, in order:

1. Add browser checks for module and edge selection, dimming, descriptions, reset, touch, keyboard, responsive layout and static fallback; confirm failure on the current static figure.
2. Map nodes and paths in the existing 3000 × 1056 image. Author two-sentence descriptions against `paper/main.tex`: Sensorless Interaction Estimation, Causal Physical Interaction Representation, Interaction-Conditioned Action Generation, Whole-Body Compensation Generation. Describe projected loads as proxies; do not add supervision or accuracy claims.
3. Add `assets/method-diagram.json` (geometry and text), `assets/method.js` (progressive enhancement), scoped styles and a Method-only HTML wrapper. Preserve the existing static image when scripting/data is unavailable.
4. Verify the actual visible highlight and explanatory text, all node/edge references, unchanged image bytes, phone layout and existing site/chart tests. Review screenshot evidence.
5. Package and publish the explicitly changed website files to the existing GitHub Pages branch; check deployed bytes and the live interaction.
