# Visual and host acceptance: allow picMOS to lose

This is an executable-by-operator protocol, not a completed experiment. The associated
[30 cases](benchmark-cases.json) are frozen candidate evaluation briefs, not 30 generated
images. All native results start NOT_RUN. Development code tests never close this gate.

## Fair comparison

A = native base model + the same source files + a competent image brief.
B = the same host/model/tool access and source files + picMOS + the identical user brief.

Baseline working instruction: Produce the requested artifact using the actual available
image tool. Resolve subject/action, composition, viewpoint, lighting and material/style
in a coherent brief. Respect explicit count, copy and preservation constraints. Inspect
actual output when permitted and make the smallest authorized correction. Ask only for
missing material inputs. Do not claim unperformed checks.

Use separate fresh conversations. Keep model selection, date/client/mode, files and
per-artifact call/repair budgets comparable and recorded. Begin with one generation per
requested artifact in both arms, then a separately matched single repair when appropriate.
The operator must accept the actual run budget; selecting this reference is not permission
to spend arbitrary native calls or bypass quotas. Source-dependent cases remain BLOCKED
until the same actual source is supplied to both arms. A local code fixture is not a
native benchmark image; same-context prompt rewrites are not separate model runs.

## Evaluation

Record expected objects/count/attributes/spatial relations, exact copy, crop and protected
features before judging. Keep these adherence/preservation checks separate from craft,
brief fit and meaningful distinctiveness. Use source/output comparison for edits. Numeric
file checks cannot establish face identity, authenticity, originality or label correctness.

Shuffle labels and left/right order for blind human pairwise review; conceal condition
labels from the reviewer, not from the operator. Ask which output better satisfies the
specific brief, whether its idea is interchangeable with unrelated briefs, and whether
craft or preservation failures dominate. Allow ties, uncertainty and intentional
conventional work. Do not reward picMOS terminology or the longer explanation.

Retain raw outputs, actual calls/errors, corrections, elapsed time where measured,
reviewer judgements and all failed cases. No cherry-picking a flattering image. Report
per-domain results, hard failures, ties and revision burden; no one opaque score.
A small pilot supports only that pilot. A global 'best' or 'never generic' claim remains
unsupported without a suitable, much broader comparison.

## Separate host behaviours

Test explicit picMOS invocation, natural image requests without its name, irrelevant
requests, missing image input, REVIEW without generation and PROMPT_ONLY without generation
in actual new sessions. Skills access/loading and output compliance are separate records.
If the host cannot expose load provenance, mark it UNKNOWN. A familiar response or a
correct package does not establish ambient activation. Follow real host output rules,
including empty final text when the native image tool requires it.

## Feature ablation and next decision

After a usable baseline comparison, remove one feature at a time under equal budgets:
art-direction specificity, reference-role separation, preservation contract, or optional
file helper. Retain only features with useful gain or bounded risk reduction; shrink
neutral overhead. Prefer eight stratified pilot cases first (C01/C04/C09/C13/C17/E01/E03/E06),
then the whole predeclared suite. This recommendation is a testing order, not a result.

## Optional preparation helper, not a completed study

`scripts/benchmark.py` provides `build_pairs(cases, seed=...)`, `export_pairs(...)` and
`summarize_votes(packet, votes, reviewers)`. Use only actually produced PNG outputs. A
case has id, brief, A/B local paths, optional source and declared criteria. A is the
competent baseline; B is the candidate. Pair preparation reads files and assigns neutral
left/right labels; it neither generates images nor creates fresh host sessions.

Export requires explicit authorization and new destinations. The operator key must sit
outside the reviewer directory. Source hashes are rechecked before copying. Original
image metadata remains, so label blinding is not guaranteed perfect blinding. No remote
sharing is performed. Returned pairing status cannot attest native execution or review.

Record actual submitted votes with pair_id, criterion, reviewer_id and choice LEFT,
RIGHT, TIE or ABSTAIN. Declare reviewers as human, model or operator; these types are
not authenticated. Duplicate/unrequested votes are rejected; missing/empty data cannot
be a completed study. Counts stay per criterion and reviewer type; repeated ratings are
not independent cases. No global quality score or statistical superiority is inferred.

The packet checksum catches changes, not a person who rewrites the packet and checksum.
Typed structure and cross-field bindings are checked separately. Local synthetic tests
of this helper are not the native visual experiment.
