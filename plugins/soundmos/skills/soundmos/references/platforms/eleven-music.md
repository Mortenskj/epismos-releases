# Eleven Music adapter

**Verified public docs: 2026-09-27.** Registry: [capability-registry.yaml](../generation/capability-registry.yaml).

## Current control model

Eleven Music dokumenterer Music v2.5 (med v2 også tilgængelig), almindelig text prompting, Composition Plans, Audio Reference og inpainting. En almindelig `prompt` og en `composition_plan` er alternative inputveje i det dokumenterede API — brug ikke begge som om de var samme felt.

## Vælg inputform

**Quick prompt:** når brugeren vil have hurtig sangretning og ikke behøver præcis sektionel kontrol.

**Composition plan:** når sektioner, lyrics, varighed, positive/negative styles eller context adherence skal specificeres eksplicit. Planen består af ordnede chunks; hold dette syntaxformat lokalt til Eleven.

**Audio Reference:** når brugerens lovlige reference skal styre musikalske karakteristika. Det er ikke det samme som inpainting/remix.

**Inpainting:** når et eksisterende Eleven/source-song setup skal bevare referencechunks og regenerere et afgrænset område. Brug ved bounded repair, ikke som universel “bedre end regen”-regel.

## Oversæt soundMOS-briefet

Bevar først song intent, lyrics/locks, hookfunktion, vokaladfærd, instrumentroller og arrangement arc. Vælg derefter enten `ELEVEN PROMPT` eller `COMPOSITION PLAN SPEC`. Ved plan-output: giv kun de sektioner og controls opgaven behøver; opfind ikke et JSON/API-kald, hvis brugeren blot skal have en menneskeligt anvendelig brief.

## Evidensgrænse

Planlimits, modelnavne og referencefunktioner er FAST_MOVING. Dokumentation viser capability, ikke konto-adgang eller optimal musikalsk kvalitet.
