# Modern web capabilities, performance and progressive enhancement

**Load when:** choosing frontend capabilities, implementing responsive layouts, adding motion, investigating slowness or reviewing browser compatibility.  
**Evidence cutoff:** 2026-10-21. Source IDs resolve in `sources.json`.  
**Status:** documentation reviewed; browser support for a particular release target and product performance remain NOT_TESTED.

## Contents

1. Define the supported experience
2. Capability selection cards
3. Compatibility and freshness
4. Performance as interaction quality
5. Delivery architecture and verification

## 1. Define the supported experience

Start with the task that must survive. A content page should remain readable; a form should preserve entered information; a core transaction needs a dependable completion path. Distinguish that minimum service from optional visual enhancement. A fallback need not look identical, but it should preserve the promised task.

Build usable CSS first and layer advanced features with suitable feature queries. MDN demonstrates this approach with `@supports`: unsupported enhancement should not erase the working layout. Support for a declaration is not proof that the entire composition renders correctly. [WEB-030]

Before choosing a framework, write down page types, data freshness, authorization, editing requirements, interaction density, expected devices and failure behavior. A static editorial page, a collaborative editor and an authenticated operational dashboard have different needs. Treat server rendering, static generation, client rendering, hydration and partial activation as architectural options; select them against the actual task and measure the resulting costs.

**uiMOS proposal:** every optional capability gets a small contract containing benefit, trigger, fallback, failure mode and verification. Reject dependency additions that solve no identified problem. Conversely, do not write a fragile bespoke substitute merely to claim zero dependencies.

## 2. Capability selection cards

### Container queries

**Use for:** a reusable card or tool that must adapt to the space its parent gives it. Size queries require an appropriate containment context and affect descendants. Container-query units express sizes relative to the eligible container. [WEB-008]

**Avoid:** assuming that a page-wide viewport breakpoint accurately predicts component space in sidebars, split panes or embedded panels. Keep the base component usable if the enhancement is absent. Test the same component at its narrowest realistic container and with unusually long content. Do not assume size, style, scroll-state and anchored queries share identical support.

### Subgrid

**Use for:** alignment across nested structures, such as shared card headings, prices and actions. Subgrid adopts parent tracks instead of establishing unrelated nested tracks. The retrieved MDN page labels the core feature widely available, with cross-browser availability since September 2023. [WEB-009]

**Avoid:** aligning unrelated content merely because symmetry looks tidy. Test collapsed layouts and missing fields. An empty price or optional action must not create misleading empty visual structure. Preserve meaningful document order when the grid is removed.

### Relational selectors with `:has()`

**Use for:** styling a component according to relevant descendants or adjacent structure, reducing purely presentational JavaScript. The retrieved MDN page reports availability across browsers since December 2023. Its performance guidance cautions against broad, complex selectors during dynamic mutations. [WEB-010]

**Avoid:** sweeping selectors rooted at the entire document when a small component boundary will do. Keep state ownership understandable. CSS can reflect DOM state; it should not become an opaque substitute for the application state model. Profile suspected slow selectors on a representative page.

### Popovers

**Use for:** supplementary, non-modal content anchored to a user's action. The Popover API supplies top-layer presentation and declarative control; a popover remains non-modal. The retrieved MDN descriptor says Newly available since January 2025, with subfeature variation. [WEB-011]

**Avoid:** assuming a popover is automatically an accessible menu, combobox or dialog. Choose the appropriate widget semantics and keyboard behavior separately. Test light dismissal, focus movement, clipping, small viewports and the case where the trigger disappears. Required instructions should not be available only on hover.

### Anchor positioning

**Use for:** connecting an overlay's geometry to a trigger, including alternate placements when the preferred position would overflow. This can remove some manual position-calculation code. [WEB-013]

**Avoid:** shipping one hard-coded placement without an overflow strategy. Test every viewport edge, scrolling ancestors, zoom and long overlay content. Keep a conventional layout or a verified positioning fallback for unsupported combinations. Treat visibility, sizing, association and fallback syntax as separate capability decisions.

### View transitions

**Use for:** communicating continuity between states or pages when the relationship matters. The platform distinguishes transitions within one document from navigation between documents. A transition is an enhancement around a valid state or navigation update. [WEB-014]

**Avoid:** making successful data updates depend on an animation finishing. Specify focus and scroll behavior independently, and allow immediate rendering when motion is reduced or the API is unavailable. Test rapid repeated navigation, interrupted transitions and back navigation. An attractive morph cannot repair missing history semantics.

### Scroll-driven animation

**Use for:** optional progress or illustrative relationships tied to scroll/view progress. `animation-timeline` supports timelines such as `scroll()` and `view()`; the retrieved MDN page still marks it **Limited availability**. [WEB-015]

**Avoid:** hiding essential content until a timeline reaches a point, taking over the user's scroll, or presenting a visual effect as a prerequisite to reading. Provide a static representation and a reduced-motion path. Distinguish scrolling the document from manipulating an intentional diagram.

## 3. Compatibility and freshness

A feature-family announcement is not a complete browser matrix. The January 2026 web.dev article says CSS Anchor Positioning arrived in Firefox 147 and became Baseline Newly available. Its compatibility widget is live data rather than an immutable historical snapshot. [WEB-032]

The currently retrieved MDN `position-anchor` page labels that property Newly available since **September 2026** and warns that parts of its latest syntax may not be implemented everywhere. These are different scopes of evidence; this pack does not resolve the discrepancy into a single universal support date. [WEB-031]

For implementation, record the exact property/API and values needed, the relevant browser versions, embedded webviews where applicable, and the retrieval date. When the matrix is not available, label support UNVERIFIED and design an adequate fallback. Do not substitute “Baseline 2026” for the actual users' installed browsers.

**Feature adoption test:**

1. Verify the exact documented syntax and required subfeatures.
2. Confirm a usable no-feature path.
3. Test the enhancement in the supported environments.
4. Exercise reduced motion, zoom and unusual content.
5. Decide whether the measured benefit justifies additional maintenance.

This is a proposed engineering gate. It does not require freezing all products to old technology; it makes the adoption decision explicit.

## 4. Performance as interaction quality

Core Web Vitals currently comprise LCP, INP and CLS. Google's recommended good thresholds are **LCP ≤2.5 seconds, INP ≤200 milliseconds and CLS ≤0.1**, assessed at the 75th percentile, with mobile and desktop segmentation. These measures cover loading, responsiveness and visual stability rather than the whole user experience. [WEB-021]

Use them with task outcomes, not as a substitute. A page can load quickly and still hide the correct action. A form can pass the initial load check and become sluggish after many edits. Label lab results as lab results; real-user performance requires field observations with a defined collection and aggregation method.

For LCP, inspect discovery, transfer and rendering delays. Avoid lazy-loading the likely LCP image; ensure the resource can be discovered promptly and use priority deliberately. Prioritizing every image removes the usefulness of priority. [WEB-023]

For INP, identify the slow interaction and its input delay, processing and presentation components. Optimize the measured bottleneck rather than assuming every delay is a large JavaScript bundle. Long tasks, event work and rendering can each contribute. [WEB-022]

For CLS, reserve appropriate image/video dimensions and space for delayed embeds or other inserted content. Test late font and content arrival, rather than relying only on a fast cached development load. [WEB-024]

**uiMOS performance policy:** set a project-specific budget before adding decorative layers. Track critical-route transfer size, main-thread work, interaction latency and visual stability. A fixed “all sites must be under N kilobytes” rule would ignore differing product requirements; an unexplained multi-megabyte background on a simple service page is nevertheless a concrete cost to justify.

When a rich effect is expensive, test its removal before optimizing it. If it contributes no observable task or brand value, deletion can be the highest-quality performance improvement. If it is central to a visualization or demonstrator, simplify quality levels or load it only when relevant.

## 5. Delivery architecture and verification

Define real assets separately from placeholders. An image URL that works on the developer's machine is not a durable asset strategy. Record format, dimensions, intended crop, alternative text or decorative status, and loading priority. For typography, test actual production font loading, fallback wrapping and available character coverage.

For data-rich interfaces, distinguish a full document from a virtualized viewport. Virtualization can make large collections feasible, but the implementation must preserve task access, focus and meaningful row identity. Do not remove semantics to gain a benchmark without checking what users can still do.

**Proposed verification matrix:**

| Check | Observable result | What it does not prove |
| --- | --- | --- |
| HTML/DOM inspection | Elements and relationships exist | Visual usability or AT interoperability |
| Screenshot at named viewport | Appearance in that render | Keyboard, network or transaction behavior |
| Scripted journey | Named actions and assertions passed | Every user or environmental condition |
| Lab performance trace | Reproducible bottlenecks under stated settings | Production percentiles |
| Field telemetry | Observed population and distribution | Unobserved users or causal business improvement |
| Manual accessibility session | Behavior in named AT/browser combination | Universal conformance |

Capture failures before changing the implementation. Re-run the relevant journey after the smallest repair, plus a nearby positive control. Stop broad testing when the remaining uncertainty no longer threatens the agreed release criteria; do not confuse endless checks with higher confidence.

**Handoff requirement:** provide the implementation decision, evidence, fallback and known limitations. “Modern October 2026 UI” describes a dated knowledge snapshot and capability set; it is not a promise that every new feature should appear on every page.

