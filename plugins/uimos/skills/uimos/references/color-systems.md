# Color, tokens and visual systems

## Contents

- Semantic roles
- Contrast and rendering
- Themes and materials
- Token governance

## Semantic roles

Start with roles such as canvas, surface, elevated surface, text, secondary text, border, focus, accent, success, warning and danger. A role is a promise about meaning, not merely a shared hex value. GOV.UK distinguishes functional colors and directs authors to use them only in their intended contexts. uiMOS generalizes the maintainability idea while preserving the product's own palette. [VIS-006]

Document state pairs: default/hover/active, selected/unselected, enabled/disabled, pending/success/error, focused/unfocused. Ensure the same color does not casually mean both a benign brand accent and a destructive action in adjacent controls. Use text, shape or icon labels for meaning that must survive color changes. Do not rely on a color-vision simulation alone to establish actual accessibility.

## Contrast and rendering

For WCAG 2.2 AA text contrast, the ordinary threshold is 4.5:1; defined large text uses 3:1. Exceptions include inactive controls, purely decorative content and logotypes. Large text is defined in points, not simply any heading tag. Record actual foreground/background and the relevant category. [VIS-013]

Meaningful non-text graphical and UI-state information generally requires 3:1 against adjacent colors, with defined exceptions. This does not mean every border or every sequential hover/default color pair needs 3:1. W3C explicitly treats thresholds without rounding up. [VIS-014]

For a flat opaque sRGB pair, a contrast calculation is a useful reproducible check. For transparency, gradients, images, blending, video and animated backgrounds, identify the actual composited backgrounds throughout the interaction. A flat-color helper cannot certify those cases. Test the least favorable relevant region and state, and inspect actual readability; thin strokes can remain difficult even when nominal colors pass.

OKLCH separates lightness, chroma and hue in a way useful for deliberate palette work. Its numeric lightness is not a WCAG contrast ratio and equal steps do not certify readable text. Check rendering/gamut and the precise values/features supported by the target browsers. [VIS-015]

## Themes and materials

Create explicit light/dark semantic mappings. Do not invert the entire page; images, charts, borders, elevation and status colors need separate decisions. Respect user preferences and preserve an explicit override when the product provides one. Test native controls, selection, error messages and focus rings in each theme.

Forced-colors modes can replace the author's palette. Preserve visible component boundaries and essential meaning using native semantics and system colors where appropriate. Do not disable user color adaptation globally to preserve branding. [VIS-016]

Translucent glass, soft shadows, grain and blur are optional material treatments. Their purpose could be depth or separation; their costs can be contrast variance, GPU work and visual clutter. Place long reading or dense task content on sufficiently stable surfaces. Treat a famous platform's material style as context-specific design guidance, not an automatic web default. If content or controls become hard to see, simplify the material before adding more layers.

## Token governance

Use primitive tokens for raw values, semantic tokens for purpose and component tokens only when the component needs a specific contract. Avoid a token per one-off pixel; that hides arbitrary design under elaborate naming. Document owner, allowed use, modes, version and deprecation when the system is shared.

The DTCG 2025.10 Format Module describes an interchange representation with typed values and references. Its status is a Community Group specification, not a W3C Recommendation. Validate tool support before promising round-trip interoperability; uiMOS's own simple palette checker is not a DTCG validator. [VIS-017]

**Falsifier:** change the theme or a semantic token and rerun a representative flow. If important states become indistinguishable or hand-maintained colors diverge, the system is not coherent yet. The outcome is a tested set of roles and states, not merely a large variables file.
