# Open-source interface engineering and reusable design knowledge

Snapshot: 21 October 2026. Audience: an AI agent designing, implementing or auditing an interface. Read this module when selecting a tool, translating a design system into code, importing components, reviewing an AI design skill or deciding what knowledge to reuse.

## Scope and evidence

The accompanying catalog contains 33 deliberately selected projects across design tools, design systems, component behavior, visual assets, charts and verification. It is a discovery map, not a ranking or a census. Every catalog entry has an inspected primary repository or official page. The depth of license inspection varies and is stated per row. No project was installed or benchmarked in this research branch. The current branch was inspected, but immutable release commits were not captured. Revalidate the exact version before adopting it.

Treat a maintainer's product description as evidence of the documented interface and intended purpose. It does not establish that a component works in the target application's browser, assistive technology, theme or composition. A large number of stars does not answer any of those questions. The decisions and tests below are uiMOS synthesis, not claims that a source has empirically validated uiMOS.

## 1. Choose the layer that is actually missing

First inspect the existing application. Record its framework, component imports, token source, styling model, content structure, browser support requirements and tests. Choose a new dependency only after locating a concrete gap.

A design platform manages design artifacts and collaboration. A design system combines conventions, components and guidance. A headless component package supplies behavior while leaving presentation open. A CSS component collection supplies visual conventions, which may still need interaction logic. A distribution system gives the application its own source copies. A test tool observes or checks defined properties. Confusing these layers leads to installing something that cannot solve the actual problem.

Use these questions in order:

1. Is this a content, hierarchy or workflow problem that requires no library?
2. Can the platform's native element express the interaction?
3. Does the incumbent system already provide a suitable pattern?
4. Is a missing behavior sufficiently complex to justify a maintained primitive?
5. Does the team's maintenance capacity support owning customized component source?
6. What must be observed in a small integration before the decision becomes durable?

Prefer an integration slice over an isolated gallery example. A useful slice might include a searchable list, an edit dialog, a validation error, a narrow viewport and one translated locale. This makes interactions between dependencies visible early.

## 2. Learn governance from design systems

GOV.UK's contribution criteria ask for evidence of usefulness, avoidance of redundant patterns, research with relevant users and versatility across contexts. The reusable lesson is to attach evidence and applicability to a pattern rather than approving it because it looks coherent. A library entry should say where it was tried and what remains unknown. [OSS-034]

USWDS distinguishes adopting principles, following guidance and using code. It explicitly supports incremental adoption. A team can use good task and content guidance without copying an entire visual language. For uiMOS, evaluate migration cost separately from the value of an individual pattern. [OSS-035]

Carbon's repository includes components, tokens, layout, typography and motion resources. Its accessibility guidance distinguishes accessible elements from the product assembled from them. This is a useful model for separating foundation rules from application validation. Do not import accessibility as a brand attribute. [OSS-004, OSS-036]

Primer is a reference for a mature product component system; Fluent is a reference for React and web-component implementation. Neither should become a universal visual default. Their original product environments are evidence about where to study them, not evidence that another audience needs the same density, navigation or interaction conventions. [OSS-006, OSS-007]

Material Web illustrates why brand reputation cannot substitute for maintenance inspection: its README explicitly stated maintenance mode pending new maintainers when retrieved. A design language may remain a useful reference while a specific implementation has a different adoption risk. Check the repository, package and release independently. [OSS-005]

**Pattern: evidence-bearing component record.** Store intent, anatomy, inputs, states, keyboard behavior, content rules, token dependencies, usage limits, tested contexts and migration notes. Keep this record next to the implementation. A visual screenshot alone is incomplete. Reject a new component when an existing one satisfies the requirement without a material usability cost.

## 3. Select behavior before decoration

React Spectrum and React Aria are different offerings in one repository: Spectrum implements Adobe's system, while Aria offers unstyled behavior. Their quality documentation describes labeling, localization and a stated screen-reader test matrix. This makes them candidates for demanding input interactions, but the application still owns correct labels, content, layout and integrations. [OSS-008, OSS-037]

Radix provides low-level primitives that can be adopted incrementally. Its composition documentation identifies a concrete failure mechanism: replacing a trigger with an unsuitable element, dropping passed props or breaking a required reference can defeat function and accessibility. A wrapper that preserves the appearance may still discard the behavior. [OSS-009, OSS-038]

Base UI documents unstyled React components. Compare it against actual requirements and the installed version, rather than assuming that similar author backgrounds make it API-compatible with another library. The current license text was inspected as MIT. [OSS-010, OSS-041]

Ark and Zag offer another architecture: components and reusable state-machine logic across framework adapters. The transferable idea is to make interaction state explicit. Opening, selecting, filtering, validating and dismissing are transitions with consequences, not independent click handlers. The value in a given application remains something to test. [OSS-012, OSS-013]

Headless UI offers React and Vue packages. Its README warns that insider builds do not follow semantic versioning. If a demonstration requires an unstable build, do not silently promote that build into the project's production baseline. [OSS-014]

**Integration probe.** Render the actual wrapped component, navigate it with a keyboard, open and close it repeatedly, inspect focus after dismissal, test an error and verify the accessible name. Include a label longer than the design example. Check that the styling layer does not hide focus, swallow a disabled state or make the popup unreachable. A package's isolated tests cannot prove this integration.

## 4. Understand the ownership model

shadcn/ui describes itself as a component code distribution platform. The application receives editable component source. This supports deep customization and local inspection by an agent, but it also moves the responsibility for reviewing upstream changes into the project. Preserve the originating version, record intentional deviations and keep regression examples for behavior that has been customized. [OSS-011, OSS-039]

Mantine, Ant Design and Material UI provide broader styled component ecosystems. They can be useful when their conventions fit the product and delivery constraints. The correct question is whether the available components and customization model fit the task, not whether a project has the longest feature list. Inspect the exact package: Material UI's core repository terms do not establish the terms of every related commercial template or extension. [OSS-015, OSS-016, OSS-018]

daisyUI's repository identifies a Tailwind CSS component library. A styling vocabulary is not by itself a proof of complete keyboard, state or validation behavior. When choosing a CSS-based approach, list which interactions are native and which require additional logic. Avoid adding a large second system just to make one component look different. [OSS-017]

Floating UI distinguishes anchored positioning from React interaction utilities. Keeping a popover inside the viewport and making it operable are related but separate jobs. Verify collision handling, clipping, focus behavior and dismissal rather than treating a correctly positioned box as a completed interaction. [OSS-033]

**Ownership decision record.** Write the maintained upstream, exact installed version, local customization boundary, upgrade owner and integration test. If the team cannot state who will maintain a forked behavior, prefer a smaller customization or a supported extension point. This is a maintenance heuristic, not a prohibition on owning code.

## 5. Reuse visual design tools without confusing representations

Penpot is an open-source design platform with self-hosting and open-format foundations. The repository documents tokens, components and variants. Those capabilities make it a candidate where teams need control of their design infrastructure. The paid enterprise offering has its own product scope; do not describe every governance feature as part of the basic open-source package. [OSS-001, OSS-047]

Excalidraw is useful for diagrams and deliberately rough interface exploration, and its repository describes an open JSON format. Use a low-fidelity artifact when the question is about sequence, grouping or missing information. Do not mistake a sketch for a specification of keyboard behavior, error recovery or responsive layout. [OSS-026]

Onlook's README distinguishes the open-source visual editor from a newer hosted product in early access. Record which surface is under evaluation. Source availability, hosted availability and supported workflow are different facts. A convincing demo does not prove that the version being adopted can edit the existing repository faithfully. [OSS-027]

tldraw is an instructive counterexample to loose use of “open source.” Its official licensing page explicitly describes the SDK as source available and states that SDK-covered packages are not open source. Some examples have separate MIT terms. Classify the exact artifact; public source does not imply unrestricted production use. [OSS-028]

**Round-trip probe.** Change a token, edit a component variant and add a real content example in the chosen design/code workflow. Inspect what survives export and re-import. Look for detached instances, duplicate values, arbitrary positioning and lost relationships. Define whether the design file or running code is authoritative for each property.

## 6. Read licenses at the artifact boundary

Use “open source,” “source available,” “free to use,” “free tier,” “public domain” and “commercial product” as different classifications. A project can combine them. The catalog records observed declarations, not a blanket legal clearance.

Concrete examples demonstrate the need for a narrower check. GOV.UK Frontend distinguishes MIT code from Open Government Licence documentation. Fluent distinguishes code from referenced fonts and icons. USWDS includes separately licensed material inside an otherwise government/public-domain project. Lucide's inspected license contains ISC terms and an additional MIT notice for listed Feather-derived icons. Google Fonts organizes files by licensing and family metadata; this is not permission to assign one license to every asset in the repository. [OSS-002, OSS-007, OSS-040, OSS-043, OSS-023]

Before shipping copied code or assets, identify the exact files, their license and required notices. Preserve provenance when modifying them. Check dependencies and external media separately. Inspect a release archive or pinned source, not only a current homepage. Do not strip attribution on the reasoning that a package is “free.”

This handbook contains original synthesis and links; it does not incorporate third-party implementation code, fonts or artwork. If a future uiMOS task copies such material, the task needs its own provenance and license record.

## 7. Borrow mechanisms from AI design tools, then test them

Impeccable documents a separation between durable product context and surface-level visual direction, alongside design commands, browser iteration and deterministic checks. The useful mechanism is to retain product truth while making individual design interventions reviewable. The repository's rule and command counts are descriptions of the tool, not proof of better outcomes. [OSS-024, OSS-046]

UI UX Pro Max documents searchable design guidance, stack-specific material and a master design-system file with page overrides. The useful mechanism is retrieval at the relevant scope. Industry-to-style mappings should remain suggestions; a sector label cannot determine what a particular user needs. Do not promote a repository's “professional” or “intelligent” language into measured effectiveness. [OSS-025, OSS-045]

For uiMOS, keep retrieval small and explicit. Read the product brief, incumbent design tokens and only the references needed for the current change. Do not concatenate multiple skills' stylistic prohibitions. If one says “avoid gradients” and another says “create expressive color,” resolve the product intent instead of obeying whichever instruction came last.

**Transfer card.** Record the original mechanism, what uiMOS borrows, the context in which it may help, the burden it introduces and a test that could show no benefit. Examples include persistent product context, scoped overrides, state inventories, browser-based comparison and deterministic contradiction checks. A copied command name is not a transferred mechanism.

## 8. Treat motion, icons, fonts and charts as task resources

Motion's core is MIT-licensed and its repository distinguishes Motion+ material. It supports several kinds of animation, but no animation primitive makes its use necessary. Identify whether movement explains continuity, confirms an action, directs attention or provides optional expression. If it only consumes time before the task becomes available, test a version without it. [OSS-019]

Lucide provides a consistent icon family. Keep consistency within a task, but give controls meaningful names and visible labels when necessary. An icon family cannot settle whether a metaphor is understood. Use the actual target language and cultural context when evaluating ambiguous symbols. The asset license and the interface's usability are separate checks. [OSS-022]

For fonts, inspect language coverage and the actual file being distributed. Try realistic long labels, numerals, dates and user-generated text. Compare loading and fallback behavior. A typeface that is appropriate for a short marketing title may fail in a dense working table. The catalog's Google Fonts entry is a source for candidates, not a recommendation to request every font through a remote service. [OSS-023]

D3 offers lower-level visualization building blocks; Vega-Lite offers a declarative grammar; ECharts offers a charting library. Choose a layer based on the required encoding and interaction, not on the novelty of the demo. Keep the data transformation explicit and provide a useful textual or tabular route to important values. Valid code can still encode the wrong comparison. [OSS-020, OSS-021, OSS-029]

**Motion-and-data probe.** Run the chart or transition with reduced motion, sparse and extreme data, narrow width and a keyboard. Inspect the actual state after interruption. Where a visual cannot be understood without sight or precise pointer input, identify the alternative path before polishing it.

## 9. Build an observation surface, not a badge collection

Storybook documents isolated component development and testing. Use it to expose relevant states: short and long content, empty and full lists, selected and unselected items, invalid values, disabled actions and theme variants. Add a story because it reveals a meaningful condition, not to inflate the component count. [OSS-030]

axe-core reports automated findings and can mark uncertain cases for manual review. A clean scan is useful evidence for the checks that ran. It is not evidence that every task can be completed with assistive technology. Avoid presenting a vendor's average detection estimate as a guaranteed percentage for the current site. [OSS-031]

Playwright drives Chromium, Firefox and WebKit. Use it to observe real user flows and guard against regressions in the environments actually executed. A screenshot test and a functional test answer different questions; preserve both when the risk requires them. Passing one engine does not prove all engines passed. [OSS-032]

A proportionate acceptance record names the task, environment, checks executed, artifacts observed, failures and remaining boundaries. Do not fabricate a score for taste. Visual judgment can be documented through comparisons and reasons without pretending to be a universal numeric metric.

## 10. A compact adoption procedure for the agent

1. Identify a concrete missing capability and preserve the incumbent stack.
2. Read primary documentation for two plausible candidates when a comparison is needed.
3. Inspect maintenance state, exact package terms and the supported integration model.
4. Build the smallest representative slice using real content and one adverse condition.
5. Observe the behavior, accessibility and operational cost that could defeat the choice.
6. Record what was kept, modified or rejected and the exact unresolved uncertainty.
7. Stop when evidence distinguishes the options sufficiently; do not install the whole catalog.

Candidate rejection is not a negative evaluation of the project. A capable library can be the wrong dependency for the current interface. Equally, familiarity and consistency are legitimate benefits: do not replace a working component simply to avoid a recognizable visual family.

## Glossary for retrieval

- **Headless:** behavior with minimal or no prescribed visual styling.
- **Primitive:** a lower-level building block used to construct a richer component.
- **Design token:** a named design decision represented as data and mapped into implementations.
- **Semantic token:** a token named for a role such as error text rather than a raw color.
- **Compound component:** cooperating parts exposing a shared interaction model.
- **Controlled state:** a parent or external owner supplies the current value and receives changes.
- **Uncontrolled state:** the component manages its own value, usually with initialization inputs.
- **Slot/composition:** supplying another element or component inside a behavior contract.
- **State machine:** explicit states and permitted transitions for interaction behavior.
- **Registry:** a distribution index for reusable components or related resources.
- **Visual regression:** comparison of rendered output against an accepted baseline.
- **Conformance claim:** an assertion about meeting stated criteria; its scope and evidence must be named.
- **Source available:** inspectable source with rights that may differ from an open-source license.
- **Provenance:** origin, version and transformation history of reused material.
- **Round-trip fidelity:** how well meaning and structure survive transformations between tools.

