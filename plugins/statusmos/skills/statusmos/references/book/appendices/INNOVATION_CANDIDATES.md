# Innovation opportunities — unproven hypotheses

## I01 — Version-bound delivery evidence passport

**Problem:** A report remains “green” even after significant code, config or permission changes. **Mechanism:** Bind proof to a canonical artifact digest and current authorization/config version; invalidate only affected claims when inputs change. **Closest precedent:** software supply-chain attestations such as SLSA and existing CI artifact metadata. **Novelty claim:** NONE; the potential distinction is a maintainable customer-facing combination. **Cheap falsifier:** change an irrelevant CSS rule and a relevant permission policy separately; evidence passport should neither trigger everything nor miss the permission change. **Failure criterion:** material claims remain green after relevant changes.

## I02 — Customer acceptance by recovery proof

**Problem:** Source deliveries are labeled “complete” without evidence that a new operator can restore them. **Mechanism:** a controlled staged restore + independent operator trial and acceptance receipt. **Closest precedent:** disaster recovery drills, backup validation and handover checklists. **Novelty claim:** NONE. **Cheap falsifier:** blind a second authorized operator to the creator’s live environment; ask them to build, deploy and restore in an isolated tenant. Compare recovery steps and missing-credential incidents with existing handover practice. **Failure criterion:** recipient still depends on originator to finish.

## I03 — Argument-bound authorization for AI-assisted action

**Problem:** consent to one AI action is overgeneralized to a different action or amount. **Mechanism:** server-side policy using subject, resource, exact argument digest, approval expiry and budget before execution. **Closest precedent:** policy-as-code (OPA), transaction authorization and delegated OAuth; security mechanisms are not new. **Novelty claim:** NONE. **Cheap falsifier:** vary target tenant, recipient, amount and action after approval and confirm rejection while preserving authorized behavior. **Failure criterion:** any unauthorized action succeeds or legitimate activity becomes unusable.

**Innovation governance:** No patents, publication, external writes or real-user security tests are implied. Distinguish measured engineering utility from legal novelty and market opportunity. Prefer I02 as first low-risk user-value experiment, but do not declare superiority without a prospective comparison.
