# Suno adapter

**v6-family, Variety og Max Mode genkontrolleret: 2026-10-24** i [Suno v6 FAQ](https://help.suno.com/en/articles/13924481). Øvrige kildedatoer står i [capability registry](../generation/capability-registry.yaml). Dokumentation er ikke observation af brugerens konto eller garanti for musikalsk effekt.

## Current control model

Suno kører aktuelt v6-familien (`v6`, `v6-wild`, `v6-mini`). Brug v6 som kontrolleret hovedroute, v6-wild som eksplicit exploration og v6-mini som hurtig/lightweight route efter opgaven; dette er produktpositionering, ikke en universel kvalitetsrangering.

v6 understøtter multimodale inputs og lokale plain-language edits. Edit/Remix-familien omfatter bl.a. Extend, Cover og Replace Section. Stem/MIDI/downloadmuligheder er plan-/workflowafhængige: beskriv capability betinget; antag ikke konto-adgang.

Max Mode er en dokumenteret mulighed med højere kreditforbrug. Suno fremhæver den
til længere sange, referencefølsomme covers og vokal-/stylekontinuitet. Nævn den kun,
når det kan ændre brugerens konkrete valg; undersøg faktisk adgang og pris før brug.
Den er ikke en standardkontakt for alle kladder eller et dokumenteret kvalitetsløft
for denne sang. Aktivér aldrig et dyrere generationsflow automatisk.

## Oversæt soundMOS-briefet

**LYRICS**: sung text, rækkefølge og nødvendige sektionsmarkører. Ved komplet paste-input skrives gentagne omkvæd ud. Bevar locks og korrekt MASTER; fonetiske tests er lokale testversioner.

**STYLE**: musikalsk identitet, puls/groove, instrumentroller, vokaladfærd, sektionsudvikling og production character. Beskriv adfærd og roller; undgå konfliktfyldt adjective cloud.

**SETTINGS / EXCLUDE**: kun aktuelle relevante kontroller. Variety ændrer/udvikler style-prompten; 0 bevarer fuld kontrol over de oprindelige style-tags, men er ikke dokumenteret “bedst” for alle mål. Ingen magisk slideropskrift.

## Repair

Når et take i hovedtræk virker, og fejlen er lokal, kan Replace Section/plain-language edit være relevant. Brug Extend til egentlig fortsættelse/slutning. Bevar reference-take og kontrollér overgange/restmateriale bagefter. Lokal edit er en workflow-heuristik, ikke løfte om bedre resultat eller sample-identisk preservation.

## Evidence boundary

- Tags, BPM, taktantal, toneart og performanceord er intentioner, ikke notation/garanti.
- Ét bedre take beviser ikke hvilken promptdetalje der var årsagen.
- Brugerens plan/region/klient er UNKNOWN, indtil den er observeret/oplyst.
- Remaster er ikke synonymt med traditionel mastering.

## Levering

Ved fuldt Suno-input: separate kopierbare `LYRICS` og `STYLE`; `SETTINGS`/`EXCLUDE` kun når relevant. Ved lokal edit: lever kun den afgrænsede edit-instruktion, hvis det er bestilt. Ingen QA/kilder inde i paste-input.

## Final-field contract

Dette er soundMOS-indehaverens faste leveringskontrakt, ikke en påstand om Sunos
aktuelle frontend-tæller: **STYLE <= 1000; LYRICS <= 5000**. Begge lofter gælder i
både Unicode code points og UTF-16-enheder. Et positivt heltalsbudget kan være
strengere, aldrig højere; `null`, bool, nul, negative tal og andre ugyldige budgets
kan ikke slå kontrollen fra.

Kontrollér de præcise endelige felter efter alle rettelser, sektionsmarkører og
udskrevne omkvæd. Tæl whitespace, linjeskift, afsluttende mellemrum, tags og alle
gentagelser. Ingen trimning, Unicode-normalisering eller CRLF-konvertering før
kontrollen. Labels og kodehegn uden for selve feltet tælles ikke med. Kontrollér
med en tilgængelig deterministisk tæller; vis aldrig en uberegnet præcis tælling.
Uden en sådan kapabilitet fortsættes nyttigt musikarbejde med præcis
budgetverifikation **UNVERIFIED**. En ny sluttekst kræver altid en ny kontrol;
tidligere counts/receipts gælder kun uændrede felter og kontrollerede vilkår.

Lever kun de bestilte felter. STYLE alene eller LYRICS alene er gyldigt scope;
et udeladt felt er ikke kontrolleret og må ikke kaldes godkendt. Et leveret STYLE
skal indeholde tekst. Et tomt/whitespace-only LYRICS er kun tilladt ved en eksplicit
instrumentalopgave. EXCLUDE/settings er særskilte, valgfrie felter.

Bevar den fulde master og brugerens scopebundne locks. Overlang tekst må aldrig
trunkeres eller overskrives tavst. Lav en separat pasteversion, når forkortelsen
ligger inden for den allerede autoriserede revision; kræver den et brud på en
lock, vis den konkrete konflikt og mindste nødvendige valgmulighed. Den lokale
validator ændrer ingen tekst og beviser ikke, at en master er blevet bevaret i
en anden fil eller i en anden chat.

### Lokal compose guard

Den eksisterende [compose guard](../../scripts/compose_guard.py) bruger fortsat
`paste input.json` og lowercase JSON-felter `lyrics`, `style`, valgfri `exclude`,
`required_hook` og `vocal_plan`. Mindst ét af `lyrics`/`style` skal være med, og
leverede felter skal være strings. `budget` er fortsat STYLE-budgettet (1..1000);
`lyrics_budget` er valgfrit (1..5000). Udelad et budget for standardloftet;
eksplicit `null` er INPUT_ERROR. `instrumental` er boolean og tillader tomme
LYRICS. Hook- og vokalkonfliktkontroller bevares; et `required_hook` kræver LYRICS.

Resultatet bevarer de præcise leverede strings og angiver codepoints,
UTF-16-enheder, UTF-8-bytes og feltchecks. `receipt` binder felter, effektive
budgets, instrumentalstatus og de kontrollerede hook-/vokalvilkår. En valgfri
`prior_receipt` sammenlignes med den nye kontrol; ændret tekst eller vilkår giver
`STALE_PASTE_RECEIPT` og FAIL. Det er en lokal sammenligning, ikke en signatur,
gemmekvittering eller bevis på faktisk paste. Feltorden og eksplicitte uændrede
standardbudgets ændrer ikke receipt. Brug altid den nykontrollerede sluttekst.

CLI exit 0 er `PASTE_STRUCTURE_CHECKED`, exit 1 er en konkret FAIL og exit 2 er
INPUT_ERROR. Stram JSON-parsing afviser bl.a. ukendte argumenter, dubletnøgler og
ikke-finite tal. En PASS gælder kun de leverede felter og deklarerede checks;
den beviser ikke native aktivering, Suno-adherence, sangbarhed eller audio-QA.
Normal musiklevering viser resultatet og nødvendig forklaring, ikke interne
hashes, receipts, MOS-orkestrering eller obligatoriske QA-tabeller.
