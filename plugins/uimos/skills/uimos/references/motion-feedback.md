# Motion, feedback and a living interface

## Contents

- Interaction before ornament
- Motion vocabulary
- Implementation choices
- Reduction and interruption tests

## Interaction before ornament

A living interface responds meaningfully: a filter changes results, a selection changes the available action, a pending operation exposes its state, and undo restores the prior state. Movement alone does not demonstrate interactivity. Before adding animation, specify event → state change → visible/accessible feedback → recovery. This is uiMOS's operational definition, not a claim that all usable interfaces must animate.

Carbon distinguishes subtle productive motion from occasional expressive moments and asks teams to define purpose, hierarchy, timing and reduced alternatives. It varies timing with the kind and extent of change. Those are context-specific design rules, not evidence for a universal 200ms duration. [VIS-007]

**Motion contract:** name trigger, affected element, state before/after, user benefit, duration/easing, interrupt behavior and reduced-motion equivalent. If the benefit is merely 'modern', the motion has not yet earned its cost. Prefer one coherent motion grammar to unrelated bounce, tilt, glow and reveal effects on every element.

## Motion vocabulary

| Technique | Useful purpose | Common failure | Smallest useful check |
| --- | --- | --- | --- |
| State transition | make toggle/open/selection change clear | state waits for animation to finish | activate repeatedly and verify final state |
| Shared-element / spatial continuity | preserve orientation between related views | decorative transitions connect unrelated objects | ask what persisted and where it went |
| Stagger | communicate a meaningful sequence | delays every repeated task | remove stagger; compare task completion |
| Spring | convey responsive direct manipulation | excessive bounce reduces precision | interrupt/reverse during motion |
| Scroll-linked effect | explain position or reveal a spatial relationship | scroll-jacking and unreadable moving copy | keyboard, touch and reduced-motion pass |
| Skeleton | reserve known layout during loading | implies data shape or speed falsely | slow/fail loading; show real error state |
| Progress | communicate actual completed work | invented percentages create false certainty | compare displayed state with actual work |
| Ambient animation | atmosphere or brand expression | consumes attention/energy during tasks | pause/disable; retain full meaning |

These pattern judgments are uiMOS synthesis. Test them in context rather than presenting them as experimental findings.

## Implementation choices

Use CSS transitions for simple state changes, browser-native transitions when support and fallback fit, and animation libraries when coordination or gesture behavior justifies the dependency. Do not add a large timeline runtime for one opacity change. A FLIP-style technique captures before/after geometry and animates the apparent difference; it is an implementation option, not permission to reorder semantic content. [VIS-022] Use deliberate spatial/temporal design even when a library provides springs by default.

web.dev recommends using transform and opacity for suitable effects and inspecting rendering work. That is a performance starting point, not a guarantee: large layers, filters, overdraw, texture memory and JavaScript can still be expensive. Profile on relevant devices and stop offscreen/inactive work. Avoid global `will-change` as a ritual optimization. [VIS-020]

For 3D, WebGL, shader backgrounds, Lottie/Rive or video, ask what uniquely requires that medium. Reserve a static fallback, readable content layer, loading/failure behavior and a way to stop optional movement. Do not place essential text or controls only inside an inaccessible canvas.

## Reduction and interruption tests

`prefers-reduced-motion` exposes a user's preference. Adapt the motion rather than removing the state change or required feedback. Use immediate updates or restrained opacity where suitable; a library's reduced-motion setting may preserve some animation and must be checked. [VIS-018, VIS-021]

WCAG's Pause, Stop, Hide rule applies to specified automatic moving content lasting more than five seconds alongside other content, and separately to qualifying automatic updates. Essential exceptions are bounded. A reduced-motion media query does not automatically replace the required user control. [VIS-019]

Verify: normal motion; reduced motion; rapid repeat activation; reverse/cancel mid-transition; background-tab resume; slow device; input while pending; failed load; keyboard focus before/after; and a static state that remains understandable. Do not hide content behind entrance animation unless it remains available when the script fails. Never block a ready action merely to finish an ornamental preloader.

**Falsifier:** remove all optional motion. If the interaction loses its only status cue or becomes unusable, fix its semantics and state feedback before restoring effects. If motion consumes enough time or attention to hinder the target task, reduce or remove it.
