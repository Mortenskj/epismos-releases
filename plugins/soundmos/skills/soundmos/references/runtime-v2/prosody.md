# Prosody workbench — sound first, not table theatre

Use for same-melody adaptation or an actual diction/phrasing defect. Work on supplied
lines, not imagined latest takes. Resolve original/free adaptation/same melody. Preserve
correct spelling in MASTER; contraction or phonetic variants are named local test copies.

## Annotation, then count
For each relevant source/target line: actual text; proposed syllable segmentation;
lexical stress; phrase accent; source of pronunciation/annotation; uncertainty. Count
segments, not letters or a prefilled number. A script that compares [5,5] to [5,5] merely
checks arithmetic. An automatic dictionary or model transcription can be wrong. Preserve
alternate sung reductions as alternatives, not one falsely exact universal count.

The helper check_annotation validates segmentation coverage and arithmetic. It does NOT
establish correct syllabification or pronunciation. With no segmentation it returns
UNKNOWN rather than inventing a count. Manual review stays labelled manual.

## Mapping to composition
Equal counts do not prove fit, and unequal counts can work with a melisma, pickup, tie or
natural reduction. For an exact melody, obtain the actual note/phrase representation or
usable audio. Map syllable onsets to notes, stressed syllables to salient accents, vowels
to held notes, consonants to transitions, breaths to phrase boundaries. Maintain melodic
pitches/rhythm unless the owner authorized changes. Flag a clash rather than silently
lengthening a weak suffix or dropping a meaning-bearing word. A weak suffix can be
intentionally sung on a strong note: review its actual musical context, don't ban it.

If the source is absent: still offer a provisional candidate with preserved section and
phrase slots, and name the one missing input for exact fitting. Do not call equal length
'melody verified', replace the composition, or ask for all project history again.

## Same-composition receipt
Preserve section order, phrase-slot counts, meter/tempo, melodic pitches/rhythm and the
required vocal distribution. Helper field equality only checks declarations, not sound.
Different idiomatic words may occupy the same slots; a user-requested free adaptation is
a positive control and must not be forced into the original lengths. An unknown reference
is not a reason to discard useful drafting; it is a reason not to certify exact fit.

## Assistant-owned annotation in conversation
The assistant proposes and checks the relevant segmentation/stresses; the listener is not
required to fill out a worksheet, count the whole song, export JSON or open another editor.
Disclose a disputed split only when it changes the decision. A computed count verifies the
annotation arithmetic, not the linguistic annotation. Do not trade that honesty for a claim
of automatic prosodic certainty. Technical users may request the full table or provide notes.

Reuse the exact selected reference and available phrase material. If two take links remain
unselected and exact fit matters, ask which one once; do not make the user re-enter lyrics
already present. If audio cannot be assessed, request only the needed phrase audio, notation
or a description of its stressed/held notes, when the host can accept that material. Finish
independent lexical/meaning work meanwhile. Never change the melody because this evidence
is missing, and never claim an uploaded file can necessarily be listened to.
