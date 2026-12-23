# Mureka adapter

**Verified public docs: 2026-09-27.** Registry: [capability-registry.yaml](../generation/capability-registry.yaml). Public capability ≠ account access ≠ dokumenteret superiority.

## Current control model

Mureka V9.5 er den aktuelle modelgeneration i snapshotet. Platformen dokumenterer full-song generation, audio reference, Remix, Extend, lokal Edit/Replace, Voice Clone, Splitter/stems og MIDI-relaterede workflows. Mureka Co beskriver conversational production/DAW-orchestration, men current officielle overflader har været uenige om præcis DAW-host-support: lov derfor ikke en bestemt host som Reaper uden ny entydig kilde.

## Oversæt soundMOS-briefet

Giv først sangens intention, lyrics/sprog, hookfunktion, puls, vokaladfærd, instrumentroller, sektionsfunktion og production character. Brug Mureka-referenceaudio kun når brugeren har/rettighedsmæssigt må bruge den, og når reference faktisk er nyttig for den egenskab der skal fastholdes.

Platformkontroller er Mureka-specifikke. Overfør ikke Suno-felter, Eleven composition-plan syntax eller Lyria steering til Mureka.

## Repair

Ved et afgrænset problem i et ellers godt take kan Mureka Edit/Replace/Extend bruges som lokal workflowroute, når den konkrete feature er tilgængelig. Bevar reference og evaluer også overgang og restmateriale; det er ikke bevis for, at lokal edit generelt slår regeneration i kvalitet.

Splitter kan give stems og dokumenteret MIDI-relateret output, men separation kan bløde eller finde færre dele i komplekse mixes. Voice Clone kræver egnet/detekterbar vocal input efter de aktuelle docs.

## Levering

Lever én `MUREKA BRIEF` med musikalsk specifikation og, når relevant, særskilt `EDIT TARGET`, `PRESERVE` og `REFERENCE INTENT`. Brug kun konkrete UI-/feature-navne, som registryet dækker. Ved ukendt plan/adgang: formuler betinget, ikke som klikgaranti.
