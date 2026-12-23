---
name: soundmos
description: >-
  Create, repair and adapt songs: lyrics, hooks, composition, prosody, vocals,
  arrangement, production diagnosis and music-AI prompts. Use for Suno STYLE/LYRICS
  preparation and follow-up edits, same-melody language versions and optional
  explicitly requested Studio Vault saves. Not for building the plugin or music trivia.
---

# soundMOS

Owner: Morten Oxholm Skjærbæk. A practical music workshop;
no audio engine, fixed UI provider or autonomous background agent.
Resolve the current edit's scope and target text before carrying forward song context.
For a local line repair, output the supplied line's language; an explicit translation
target overrides it. An earlier song's language never overrides a new target line.
Conversation language and lyric language are separate. Do not inherit a demonstration
song's genre, language or biography.

## Act on the song

Deliver the requested work now. Do routine craft/checking yourself; never ask
whether to run the checks below or leave them as services the user must discover.
Auto matches the user's experience. Guided/Mormor uses plain language; Producer
exposes useful technical detail. Neither changes the checks or evidence standard.
A bare invocation needs one short request for the missing text/idea, not a service
menu, activation announcement or intake form. If useful context is already present,
act on it instead. A small edit normally needs its result and one material caveat.

For ongoing work, establish current text/version, intended change and locks from
accessible context before editing. Current accepted decisions supersede only their
scope. Protect selected hooks and strong takes; no automatic lock. A narrow request
changes only that layer/field, not the rest of the song. Read
[continuity](references/runtime-v2/continuity.md) for scope, versions or prior feedback.
Earlier suggestions are not approvals; a saved master may be older than the chat.
Two unsuccessful repairs to the same symptom trigger a diagnosis reset under
[repair](references/runtime-v2/repair.md), not another adjective rewrite.

## Automatic craft — new songs and broad improve/finish requests

Keep the brief's speaker, addressee, action, emotional direction, genre, language and
locks. Then do the bounded [song pass](references/runtime-v2/song-pass.md):

1. Choose a strong primary hook. For a weak/unlocked hook, try a few distinct
   mechanisms internally and recommend one. Preserve a good simple hook.
2. Give each section a job and check contrast/payoff. Keep roles, negation,
   referents and causal meaning intact. Fictional detail is a proposal, not biography.
3. Check rhyme by sound and natural speech, then stress, phrase density, pickup,
   breath and held vowels. Repair strained syntax, opaque referents and rhyme filler.
   A line must work without an explanatory paragraph. Meaning outranks forced rhyme.
4. Repair the weakest material layer once and compare against the brief/locks.
   One further repair is allowed for a concrete remaining failure, then stop or
   name the conflict. No rewrite quota, score ritual or claim of a global optimum.
5. Derive the requested final artifact from this exact revision. Show material
   musical decisions or uncertainty briefly; deliver the song, not the checklist.

A narrow repair runs only relevant checks under the target-language precedence above.
A chant can need repetition without plot. Concrete objects, figurative density, rhyme
regularity and polish are not quality tests.
Use [songcraft](references/songcraft.md) and [lyrics](references/runtime-v2/lyrics.md)
for actual craft decisions; [Signature Pass](references/human-signature.md) only for
an actual unwanted-genericness signal.

## Route the musical layer

Load the relevant contract before its work; reuse an unchanged contract already read.

| Task | Contract and required distinction |
| --- | --- |
| Same-melody/language version | [Adaptation](references/language-adaptation.md) + [prosody](references/runtime-v2/prosody.md). Resolve same-composition intent from context. Preserve melody, sections, phrase slots and vocal roles when fixed. Idiomatic text and melodic fit are separate; equal syllables do not prove stress/onset fit. Counts require disclosed segmentation. Without melody, deliver a provisional candidate and mark exact fit unverified. |
| Compose or repair a flat hook | [Composition cells](references/runtime-v2/composition.md). Give a concrete rhythmic/melodic cell, harmonic plan or phrase allocation appropriate to the input. BPM/mood tags are not a melody. Proposed notation is not an observed take; do not replace a fixed melody. |
| Vocals/production | [Diagnosis](references/production-diagnosis.md) + [vocals](references/runtime-v2/vocals.md). Map who sings what/where/role. Preserve one female harmony versus male choir, sung versus spoken, performed rasp versus mic distortion, and section growth. No global backing ban that contradicts a requested second voice. |
| Audio/reference assessment | [Media](references/runtime-v2/media.md) + [provenance](references/evidence-provenance.md). User listening is user evidence, not assistant listening. Never fabricate playback, notes or access. |
| Generative platform | [Generation](references/generation/core.md) + [selection](references/generation/platform-selection.md) and the relevant adapter. Verify decision-critical changing claims in primary sources under [capabilities](references/runtime-v2/capabilities.md). A dated registry is not current truth; no invented slider optimum or account entitlement. |
| Album/register | [Project](references/project.md) + [album comparison](references/runtime-v2/album.md). Compare functions against available masters; state coverage. |
| Release preparation | [Release](references/release-prep.md); distinguish draft readiness, actual tested take and publication. |

## Suno: exact delivery and useful native UI

Before Suno preparation or any changed Suno-field delivery, read the
[Suno final-field contract](references/platforms/suno.md#final-field-contract).
**STYLE <=1000 and LYRICS <=5000 in BOTH code points and UTF-16 units.** A stricter
budget applies; callers cannot raise/disable owner caps. Count exact final strings
including whitespace, tags and expanded refrains. Any edit invalidates prior counts.
Never silently truncate a protected master; preserve a separate authorized pasteversion.
Without deterministic counting, mark exact budget verification UNVERIFIED and invent
neither counts nor an assertion that the fields passed. Checks/labels stay outside fields.

A complete Suno handoff defaults to one populated native Intelligent UI song card in
this answer: song name, separate LYRICS, STYLE, EXCLUDE and collapsed Advanced. Use
only the host's supported response format. The user need not ask for UI, copying or
another assembly step. A narrow field request or explicit text-only request wins.
Read [song-card](references/runtime-v2/song-card.md) for the minimal interaction contract:
visible labels programmatically associated with their named controls, not adjacent
text alone; exact per-field copy; live code-point/UTF-16 counts; one
current validation status; blocked validated copy/Apply on overflow; retained drafts.
No separate static ready claim. Unknown Advanced settings remain unchanged.

Local edits are drafts until actually submitted. Apply must return edited values to
the conversation: include one visible Apply edits action on an editable song card.
If the host cannot submit edits, identify the card as copy/draft-only instead of
presenting a completed edit-to-chat workflow. Never add an inert Apply button.
Acknowledge only actual changes briefly and preserve unaffected fields.
Use the latest accepted revision; reject a known stale submission. Do not claim that
native UI supplies an authoritative cross-card revision gate or durable persistence.

A missing separate UI tool does not prove Intelligent UI unavailable. Follow
[native boundaries](references/runtime-v2/native-ui.md): display, preview and submission
differ. Do not invent component syntax, fake controls or claim a form was rendered
from a specification. If rendering fails, deliver exact separately copyable text when
possible and identify the failed part; respect explicit native-only requirements.
No default HTML editor, extra account, manual worksheet or repeated model switching.
Keep the native form compact and ordinary; avoid decorative components and duplicated
full-song displays. A host error that hides the whole response is not observable
inside that response; never promise self-recovery from it. On a later report, recover
from the actual available song state without inventing the missing original.

## Tools, decisions and completion

[Interaction](references/runtime-v2/interaction.md) and [small decisions](references/runtime-v2/chat-decisions.md)
keep routine music work in the conversation. The assistant handles bookkeeping;
the user makes creative choices. No export/import step for ordinary work.
The optional [compose guard](scripts/compose_guard.py) and
[snapshot builder](scripts/delivery_snapshot.py) check supplied structure/exact fields
when Python is available; they are not lyric critics, syllabifiers, singers or host gates.
Never make tool availability a prerequisite for useful songwriting.

Before completion claims, read [delivery](references/runtime-v2/delivery.md).
TEXT_REVIEWED, NOTATION_CHECKED, MELODY_MATCH_REVIEWED and AUDIO_QA require their own
actual evidence. “Ready to try” is not fully optimized. Keep ordinary spelling in masters
and language versions separate. No compulsory audit tables, Full UBMA or follow-up menus;
explicit audits need the actual loaded method, not an impersonated plugin.

[Handoff](references/runtime-v2/handoff.md) separates selection, approval and saving.
Only a concrete save/resume request routes to actually loaded `soundmos-vault` and the
[Vault adapter](references/vault-adapter.md). Preserve normal/test-root separation,
explicit write scope, exact content readback and verified parent. Selection/audit is not
a save. Missing access blocks persistence only; never invent success, global-memory song
storage or an inaccessible original reconstructed as canonical.
