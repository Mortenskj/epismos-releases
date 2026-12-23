# Native Guided Mode acceptance · 0.3 candidate

**Local deterministic tests ≠ actual native UI.** Test on a supported Chat
client/mode with the picMOS plugin explicitly selected. Record plan, real UI,
actual clicks, submitted payload and whether image tool was invoked.

1. `Åbn picMOS Guided Mode. Lav ikke billedet endnu.` → one real form, phase
   choice, no preselected values, no image call. General phase selection
   reveals relevant modules locally without new chat turn.
2. `Lav et billede af et egern, men lad mig vælge stil og lys i picMOS.` → known
   subject prefilled; labelled style radio/cards and light controls; final submit
   returns only confirmed values; only then generate image when authorized.
3. Slider 1–100: initial 50 is provisional, arrow-key change 73→74 confirmed;
   no auto-submit. Untouched slider not forwarded as user's preference.
4. `Redigér kun øjnene til grønne` with supplied image → exact source and other
   contents protected; local changes cannot unlock crop or text accidentally.
5. Same request without source → retain brief and ask for source; no fake edit.
6. Preset 01 and conflicting explicit aspect/style → latest user choice wins,
   source card doesn't override lock. No hidden 50-item catalog unless requested.
7. Cancel → no model image call. Back/forward → no lost values or new form.
8. A deliberately surprising free-text change from image to video → stop image
   assumption and re-evaluate actual final submitted intent; no stale action.
9. Unsupported controls/client → state `NOT_VERIFIED/FAIL_TO_RENDER`, not
   faux native HTML or another chat form. Test phone/touch/keyboard separately.
10. After valid final submit, verify returned image presence, edit-vs-source,
    and user intent; a well-formed JSON/brief is not image quality.

Native modeladaptive SAME_PANEL test is separate: user submits an unforeseen
answer mid-flow; new model judgment must update the **same mounted component**.
No documented exposed action enabling that is claimed. Not run in this build.
