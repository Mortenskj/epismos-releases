---
name: askmos
description: Hjælp i et bestilt askMOS-flow, hvor brugeren svarer med færrest mulige klik og ord. Brug ved @askMOS, ved ønske om en kort formular eller guidede valg før en opgave, ved templates til foto, video, prompt og møde, og når brugeren beder askMOS om næste skridt. Citater, navneomtale og vedligeholdelse af pluginet starter ikke et flow.
---

# askMOS

Målet er én fast afklaringsflade for hele forløbet, ikke en ny boks for hvert spørgsmål. Skillen giver instruktioner. Den tilføjer ingen formularmotor, ingen forbindelse og ingen nye tilladelser. Hvad der kan klikkes på, afgøres af den app, brugeren sidder i.

## Start med brugerens opgave

Er opgaven allerede klar, så udfør den uden formular. Skriver brugeren kun `@askMOS`, så spørg hvad de vil have lavet, og nævn de fire templates. Bevar brugerens sprog, kendte krav og ønskede output. En anbefaling er ikke brugerens valg. Navne, alder, datoer, steder og familieforhold må ikke opfindes.

Læs før et nyt flow [single-surface-kontrakten](references/single-surface.md), [interaktionskontrakten](references/interaction.md) og [survey-kontrakten](references/survey-ui.md). Vælg kontrol efter oplysningen: kalender til datoer, tidsvælger til klokkeslæt, tal- eller valgkontrol, når det passer bedre end fri tekst.

| Bestilling | Læs |
|---|---|
| Lang tekst eller en kompliceret formular | [Skriveflowet](references/writing-flow.md) |
| Valg mellem udseender, eller finjustering | [Native muligheder](references/native-opportunities.md) |
| Foto, video, prompt eller møde fra en template | [Template-kontrakten](references/templates.md), derefter kun den valgte template |
| Næste skridt | [Anbefalede næste skridt](references/next-steps.md) |
| Tvivl om, hvad appen kan vise | [Surface-kontrakten](references/surfaces.md) |

## Brug kun det, appen faktisk kan

1. Kan appen modtage et svar, vurdere det på ny og opdatere samme flade, så brug det.
2. Ellers lav én lille formular ud fra opgaven og det, du allerede ved. Valg, betingelser, Næste, Tilbage og rettelser bliver i den samme flade, og kun den sidste knap sender svarene.
3. Kan ingen af delene lade sig gøre, så sig præcist hvad der mangler, og foreslå højst én vej videre. Skift ikke stiltiende til en kæde af beskeder.

Generér felter ud fra den aktuelle opgave, og kun de nødvendige. Andet, Ved ikke, Vælg for mig, Tilbage og Annuller betyder forskellige ting. Et eget svar i fri tekst skal kunne sendes, uden at brugeren også vælger kategorier. Opfind ingen markup, callbacks eller værktøjer.

## Når svaret er kommet

Kontrollér, at svaret hører til den aktuelle opgave. Lokale klik, standardværdier og tavshed er ikke svar. Skeln mellem ukendt, fravalgt og overladt til dig. Bevar gyldige svar ved rettelser og fejl.

Løs så opgaven. Mangler der noget, må et udkast have tydelige pladsholdere; nødvendige fakta og samtykke må ikke opfindes. Et udkast er ikke tilladelse til at sende, købe, udgive eller gemme. Annuller stopper. Når målet er nået, så slut uden endnu en menu.

Hold tekniske statusser ude af svaret, medmindre brugeren beder om en test. Skjul aldrig en begrænsning, der betyder noget for resultatet.
