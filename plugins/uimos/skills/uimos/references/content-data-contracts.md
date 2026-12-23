# Content, semantic data and information contracts

## Contents

- Object and action model
- Real content before visual polish
- Content states and microcopy
- Navigation and retrieval checks

The following are uiMOS operating rules, derived from the task and context approach in the intent and culture chapters. They are design proposals to inspect and test, not measured universal effects.

## Object and action model

Name the objects people actually work with: case, application, product, appointment, document, invoice or message. For each object, list its identity, attributes, relationships, lifecycle and permissions. Separate a business state such as “approved” from a request state such as “saving.” Identify which displayed values are authoritative, estimated, stale, unavailable or locally edited.

Draw the smallest useful object map before inventing a dashboard. A billing page may need an account, invoice and payment relationship; three identical statistic cards may explain none of them. If the task concerns a trend, provide the relevant time window and comparison. If it concerns a single exception, make that record and its next action prominent.

Define action scope explicitly: this field, this record, selected records, all filtered records or the account. Confirm that search, export and bulk mutation use the intended scope. When a filter changes, decide whether selections survive, reset or become partly hidden. Do not leave that decision to incidental component behavior.

## Real content before visual polish

Use representative content lengths and meaningful examples. Include a long name, missing optional field, zero count, very large value, untranslated code, long unbroken identifier and a plausible error. Label fictional organisations, claims, ratings and customer quotes as examples; do not manufacture social proof for a production page.

Create a content inventory: page purpose, primary question, required evidence, action, owner and review date. Delete redundant wording; preserve necessary explanations. Marketing copy must say what the product does, for whom, under what terms, and how someone can assess it. Avoid empty superlatives that could describe any business.

Establish a voice appropriate to the context: a playful discovery tool and a rejected benefits application need different language. Keep vocabulary consistent across buttons, headings, receipts, help and notifications. Treat labels as information architecture, not final decoration. The intent chapter contains the research-backed foundations for information scent and retrieval. [HUM-012, HUM-013]

## Content states and microcopy

| Moment | Content contract | Weak example | More useful example |
| --- | --- | --- | --- |
| Primary action | verb + object or result | Continue | Review application |
| Pending | actual work, no fake certainty | Almost there! | Saving your changes… |
| Confirmed result | what completed, durable next step | Success | Address updated. View your profile. |
| Empty collection | meaning and achievable action | Nothing here | No saved views. Save the current filters to create one. |
| Zero search results | active scope and recovery | No data | No invoices match these filters. Clear the date filter. |
| Error | specific issue, retained work, next route | Something went wrong | Your draft is saved locally. Reconnect to submit it. |
| Unknown outcome | uncertainty and status route | Failed. Retry. | We have not confirmed the transfer. Check its status before trying again. |

Examples are fictional and conditional. Never use “saved locally” or “updated” unless the implementation supports that statement. Avoid exposing private record existence in an error to someone without access. Localization may change phrasing and order; test meaning, not literal English word count.

## Navigation and retrieval checks

Test one known-item lookup, one exploratory comparison and one return after interruption when applicable. Use deep links, refresh, browser back, empty results and changed permissions. Keep the title and current-location cues coherent with the destination. Search should reveal enough context to distinguish similar records; do not mask a broken taxonomy by merely adding a search box.

For important documents and long pages, preserve headings, meaningful link text, a coherent reading order, print/export needs and searchable text. For editable or live data, decide what can be bookmarked or shared and what must remain private. A share link is a permission decision as well as navigation.

**Falsifier:** if changing realistic content breaks hierarchy or meaning, the composition has not yet been validated. If a person can complete a click sequence but cannot explain what changed, review labels, scope and result feedback before celebrating completion.
