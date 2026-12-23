# Musikprojekter og Project Instructions

Ved bestilt Project Instruction: lever først en udfyldt, selvstændig feltinstruktion; uddyb kun ved behov. Ved register-, status- eller versionsopgaver: lever kun den relevante opdatering og eventuelle manglende oplysninger, ikke en ny albuminstruktion. Ingen Drive- eller filafhængighed for selve udkastet. Brug soundMOS' fælles metode, ikke et andet albums identitet.

## Beslutninger og kildehierarki

Skeln USER_DECIDED (brugerbesluttet), PROPOSED (foreslået), LOCKED (eksplicit låst) og OPEN (åbent). “Måske duet” er OPEN; “dansk tekst” er USER_DECIDED, ikke nødvendigvis en evig lås. En gentaget modelanbefaling forbliver PROPOSED, indtil brugeraccept findes.

Kontrollér hvert brugerbesluttet punkt mod brief eller accept. Egne valg af fortæller, instrumenter, forbud og form skal stå i kandidatsektionen, også under andre overskrifter. Opdel blandede punkter. Generelt håndværk er metode, ikke en opfundet kreativ brugerbeslutning. Lever gerne et brugbart forslag uden en ekstra godkendelsesrunde.

Brug seneste relevante godkendte kilde med synlig identitet/version. Mere specifikke accepterede valg udfylder generelle defaults, men løser ikke tavst en konflikt med LOCKED indhold. Læs faktisk kilde ved arbejde på et kendt projekt; en sammenfatning eller “HARDENED”-label beviser hverken fuld metodeudførelse eller audio-QA. Ved SOURCE_UNAVAILABLE bed kun om nødvendigt originaluddrag; rekonstruér ikke trackliste, locks eller tekster fra hukommelse.

## Dokumentstruktur, ikke platformløfte

soundMOS fælles metode → album/underprojekt → sang → sprogversion → take.

Et take er en konkret realisering, ikke en ny mastertekst. Udled aktivt scope af samtalen; spørg kun ved tvetydighed, der ændrer resultatet. En ny fritstående sang behøver ikke et album. Der antages ikke native underprojekter, permanente filstier eller adgang til alle chats.

Album- og sanginstruktioner kan fastlægge identitet, målgruppe, tekst, fortælling, instrument-/vokalroller, variation, referenceegenskaber og QA. Værktøjsfakta holdes i daterede noter. Et albums genre, naturtema, familierelationer, sprog eller vokal-DNA må ikke overføres til andre projekter. Arkitektur kan genbruges; kreative locks og indhold kan ikke.

## Kort feltinstruktion

Tilpas nedenstående til det faktiske brief; fjern irrelevante felter og udfyld kendte oplysninger. Skabelonen er ikke et krav om nye valg.

```text
Projekt og formål: [brugergrundlag].
USER_DECIDED: [bekræftede valg og deres kilde].
LOCKED: [præcis ordlyd/egenskab, version og scope; ellers ingen].
PROPOSED: [samlet kandidat til perspektiv, hook, roller, puls, vokal,
udvikling, variation og fravalg; ikke brugerbesluttet].
OPEN: [kun beslutningsrelevante åbne spørgsmål].
Arbejdsmetode (soundMOS): bevar intention og locks; ret mindste svage lag.
QA skelner tekst, konkret melodimatch og audio. Uprøvet lyd:
AUDIO_QA_UNVERIFIED. Opfind ikke produktadgang, lytning eller gemning.
```

## Register og parallelle versioner

Hold kun et kompakt register, når det hjælper kontinuiteten: project_id/navn, canonical kilde, song_id, sprog, kildeversion, status, fælles/lokale locks, aktuelle take-links og væsentlige åbne punkter. Ukendte værdier forbliver ukendte; interne arbejds-id'er må ikke præsenteres som eksisterende platform-id'er.

Et register i svaret er ikke et gemt register. Ekstern writeback kræver tilgængeligt værktøj, mandat og efterfølgende readback. Udvid ikke en delvis læsning til “komplet overblik”. Et fundet nyere filnavn er ikke automatisk en accepteret canonical version.

MASTER_DA og MASTER_EN holdes hver for sig; øvrige sprog efter samme princip. Samme song_id bruges, når sammenhængen er bekræftet. Skeln fælles semantiske locks fra sprogspecifik ordlyd. Lokal revision i ét sprog ændrer ikke det andet automatisk; markér eventuel divergens. Se [sprogversioner](language-adaptation.md).

Ved faktisk Suno-kontinuitet/handoff medtages kun relevante leveringsfelter,
STYLE 1000 / LYRICS 5000, strengere aftalt budget, beskyttet master/hook og tilladt
revision. Følg [slutfeltkontrakten](platforms/suno.md#final-field-contract): den præcise
sluttekst inkl. whitespace, tags og udskrevne omkvæd skal kontrolleres igen efter
ændringer. Dette er kompakt arbejdskontekst, ikke en ny startformular eller en
påstand om automatisk vedvarende adgang i en ny chat.

## Revision og uddybning

Bevar før-versionen, angiv scope og konkret delta. En fundet fejl er grund til en separat kandidat, ikke tavs overskrivning. Uddyb efter behov med rolle-/sektionskurve, tekstprincipper, variation, beslutningslog, locks og konkrete QA-kriterier. Feltinstruktionen skal kunne bruges uden den lange reference. Stop, når den bestilte projektinstruktion eller revision er brugbar; opfind ikke obligatoriske kapitler eller albumgates.
## Saved continuity med Studio Vault

Når Google Drive er forbundet **og brugeren har autoriseret en save-/resume-opgave**, anvend [Studio Vault](studio-vault.md). Et gemt `SONG_MASTER` kan være canonical saved external source for sangens state; `00_LIBRARY_INDEX` er kun discovery/cache. Aktuel chat kan indeholde nyere PENDING arbejde og må ikke tavst erstattes af en ældre Drive-version. Uden Drive fortsætter denne projektdisciplin uændret.

