# picMOS 0.3 · valg- og returkontrakt (ingen MCP)

## Hvad er et svar?
Skeln `answered`, `unknown`, `delegated`, `omitted`, `cancelled` og `unanswered`.
- `answered`: brugerens faktisk indsendte svar, valideret mod den synlige mulighed.
- `unknown`: ved ikke. Model må ikke fortolke det som delegation.
- `delegated`: brugeren har udtrykkeligt sagt Vælg for mig, kun inden for briefet.
- `omitted`: valgfrit fravalgt felt. Ikke en tom påkrævet værdi.
- `cancelled`: stop. Ingen billedhandling.
- `unanswered`: intet valg, herunder en slider i sin foreløbige position.

Synlige valg, forslagschips, skemadefaults, forhåndsvist stilkort, hover og en
ikke-indsendt sliderposition er aldrig et `answered` valg. Udtrykkeligt tidligere
oplyste facts tæller som `user_context`, ikke nye formularvalg; bevar deres ordlyd.

## En opgave, én finish
Brug de opgavespecifikke felter i `../assets/guided/modules.json` og ikke en
universel standardformular. Hold alle lokale ændringer i samme native flade.
Input-/værdistate er lokal, indtil brugeren bruger den synlige slutknap. Ved
slutindsendelse skal mål, phase, faktiske svar, revisionsbinding og eventuel
annullering valideres igen. Lokal navigation er ikke ny modelvurdering.

`Næste`/`Tilbage` ændrer kun lokalt, når denne native mekanisme er tilgængelig.
Nye spørgsmål med frisk modelræsonnering i samme allerede monterede flade er
**UNVERIFIED**; brug ikke chat-turn + ny boks og kald den samme flade.

## Kontrakt med redigering
En eksisterende godkendt kilde og ikke-nævnte elementer er beskyttede; kun det
udtrykkeligt navngivne må ændres. `preserve` er ekstra specificering, ikke en
liste over de eneste ting der beskyttes. Tillad kun snævre integrationsjusteringer
ved billedets faktiske ændring, ikke ny grading, framing eller ændret tekst.
En valgt preset-stil kan aldrig overstyre en låst master eller tidligere godkendt
produktgeometri. `crop_policy=locked` betyder låst udsnit, ikke ny komposition.

## Udførelse efter commit
Faktisk `generate/edit/review/prompt_only/deliver` følger hoved-Skillens regler.
En prompt bestiller ikke et billede, medmindre det faktisk er brugerens handling.
Mangler redigeringskilden: behold svar, bed om den rigtige fil og udfør ikke edit.
Ingen automatisk gemning, publicering, MCP-kald eller billed-API. En valid
formular er ikke en udført billedgeneration og ikke et hostaccept-bevis.
