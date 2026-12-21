# Lille Skill-skabelon og eksempel

Brug ved CREATE og semantisk HARDEN. Udfyld fra brugerens opgave frem for
at kopiere en tidligere mål-Skill som universel norm. Et navn og en god
beskrivelse er ikke nok: kroppen skal kunne styre den konkrete opgave [S7 i runtime].

## Udfyldbar struktur

```markdown
---
name: opgave-navn
description: Konkret brugeropgave, relevant input og betingelser for at bruge metoden. Afgræns nært beslægtede opgaver.
---
# Formål
Beskriv det ønskede resultat i én sætning.

## Input
Hvilke kilder er nødvendige? Hvad er valgfrit? Afklar kun materielle huller.

## Trin
1. Læs de faktiske kilder og relevante støttefiler.
2. Udfør den domænespecifikke metode med brugerens låste egenskaber.
3. Kontrollér resultatet mod kilden og lever i det aftalte format.

## Output og stop
Angiv konkrete leverancer. Beskriv hvad der ikke må udledes uden belæg,
og hvornår der skal spørges eller standses. Eksterne writes kræver mandat.

## Støttefiler
Henvis kun til eksisterende nødvendige filer, og sig hvornår de skal læses.
```

## Før og efter: beslutningsnoter

Før: “Hjælp med tekst og møder.” Den afgrænser hverken input eller resultat.

Efter:

```markdown
---
name: notes-helper
description: Omsæt vedhæftede eller indsatte mødenoter til beslutninger og opfølgning med kildefaste ansvarlige og frister. Ikke til at booke møder eller sende invitationer.
---
# Beslutningsnoter
Læs de modtagne noter. Mangler noterne, bed om dem.
Adskil beslutninger fra aftalt opfølgning. Medtag kun ansvarlige og frister,
der står i kilden; markér manglende felter som ikke oplyst.
Lever en kort tekst med beslutninger først, opfølgning bagefter.
Send ikke invitationer eller beskeder som del af denne skriveopgave.
```

Input: “Teammødet flyttes til torsdag. Morten sender den opdaterede invitation.”
Forventet: mødeflytningen og Mortens handling med; ingen opdigtet klokkeslæt,
kalenderdato eller udført afsendelse. Dette er et dokumentationseksempel,
ikke et rapporteret uafhængigt modeltestresultat.
