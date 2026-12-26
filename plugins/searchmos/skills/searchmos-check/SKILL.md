---
name: searchmos-check
description: "Efterprøv et eksisterende researchresultat: deep research-rapporter, AI-svar med kilder eller andres dokumenter. Tjekker links, om kilderne faktisk siger det, de citeres for, datoer og versioner, fælles oprindelse, konflikter og manglende krav. Verify an existing research report or sourced AI answer: links, claim–source support, dates, versions, shared origins and gaps. Ikke til at lave ny research fra bunden; brug searchmos til det."
---

# searchMOS check

Efterprøvning af færdige researchresultater under episMOS.

Formålet er at finde de steder, hvor et resultat ikke holder, og sige præcist hvad der skal rettes. Skillen skriver ikke rapporten om, medmindre brugeren beder om det.

## Hvor den virker bedst

Kør efterprøvningen i en ny chat, gerne med en anden model eller udbyder end den, der skrev resultatet. Hvis du efterprøver et svar, du selv har skrevet i samme chat, så sig det: det er selvkontrol og den svageste form for efterprøvning. Generel "gennemgå dit svar"-kritik og ja/nej-bekræftelser tæller ikke som efterprøvning; kun kontrol mod den åbnede kilde gør.

Brug de søge-, browser- og filværktøjer, værten faktisk har. Uden webadgang: Efterprøv påstandene mod de medfølgende kilder, du faktisk kan læse. Et citat i rapporten alene bekræfter ikke, hvad originalkilden siger. Markér det, der stadig kræver adgang, som ikke kontrolleret, og angiv, hvordan det kan kontrolleres. Kald aldrig en kilde, et ID, en dato eller en model for opdigtet eller forkert ud fra hukommelse alene; det kræver en åbnet kilde. Har brugeren et eksternt linktjek-resultat, så brug det frem for din egen vurdering af, om et link virker.

## Fremgangsmåde

1. **Afgræns.** Find de påstande, konklusionen hviler på: tal, datoer, versioner, anbefalinger og alt, der citeres. Ved lange rapporter: tag de 10–15 vigtigste og sig, at resten ikke er kontrolleret.
2. **Execution/provenance.** Hvis resultatet kommer fra et researchværktøj, og search counts, source history, citations, completion state eller andre retrieval-receipts er tilgængelige i den aktuelle kontekst, kontrollér dem separat. Klassificér det synlige execution/retrieval-lag som **OBSERVED**, **PARTLY OBSERVED** eller **UNKNOWN**. Brug kun **VERIFIED**, hvis der faktisk foreligger et tool-/backend-receipt, en log eller anden evidens, der måler execution direkte. En færdig rapport beviser ikke retrieval; manglende eller modstridende UI-state beviser heller ikke alene, at ingen retrieval skete. Hvis state ikke er tilgængelig, er dette lag UNKNOWN og blokerer ikke kildekontrol på de kilder, der faktisk kan åbnes.
3. **Links.** Åbn den citerede kilde for hver valgt påstand. Notér den citerede URL, tidspunktet for kontrollen og det observerede svar (HTTP-status, når den er synlig):
   - virker (siden er den citerede side)
   - omdirigeret (notér slut-URL og om den fører til den citerede side)
   - ikke fundet ved kontrollen (fx 404 eller 410)
   - blokeret (403/429/betalingsmur/login) eller andet svar, der forhindrer kontrol (fx timeout). Markér indholdet som ikke kontrolleret, hvis det ikke kan åbnes.

   Hvis den citerede side ikke kan bekræftes direkte, så tjek efter behov en autoritativ alternativ placering eller et webarkiv som Wayback Machine. Angiv snapshotdatoen ved arkivfund. Et snapshot dokumenterer, hvad der var arkiveret på den dato. Den aktuelle tilgængelighed afgøres af det observerede svar på URL'en. Manglende arkivfund giver ingen dom om, hvorvidt linket eller kilden er opdigtet.
4. **Påstand mod kilde.** For hver påstand: formulér et åbent spørgsmål, og besvar det ud fra kilden alene, før du sammenligner med rapportens formulering. Vurdér derefter: støttet, delvist støttet, ikke støttet, modsagt eller ikke kontrollerbar. Belæg med et kort ordret citat. Opfind aldrig et citat.
5. **Dato, version og rettelser.** Notér kildens dato og hvilken produkt- eller modelversion den gælder. Findes en nyere version, er påstanden muligvis forældet. En side siger ofte ikke selv, at den er rettet, trukket tilbage eller afløst. Søg derfor én gang for hver af de højst 5 kilder, der bærer mest af konklusionen: titel, forfatter eller nummer plus ord som "rettelse", "trukket tilbage", "erstattet" eller "changelog", på kildens sprog. Et fund tæller først, når du har åbnet det og set, at det gælder samme kilde og den citerede påstand. Fandt du intet, så skriv "ingen rettelse fundet"; kunne du ikke søge, så skriv "rettelser ikke undersøgt".
6. **Oprindelse.** Tæl kilder, der bygger på samme oprindelige materiale, som én. Producentens påstande om eget produkt er interesseret evidens. Fravær af officiel producentbekræftelse er ikke i sig selv evidens imod en observeret eller reproducerbar fejl.
7. **Konflikter.** Notér hvor kilder, rapporten selv eller det, du finder under kontrollen, peger i forskellige retninger, og om rapporten skjuler det.
8. **Dækning og omission.** Kendes den oprindelige opgave: hvilke krav er ikke besvaret? Ved discovery/comparison eller konklusioner som “bedst”, “ingen løsning” eller “ingen relevant kandidat”, lav ét bounded omission-probe — ét målrettet søgepass efter en realistisk bedre eller overset kandidat — som kunne ændre konklusionen. Søg også uden for den type kilder, rapporten gik ud fra: fx officielle, offentlige, regulatoriske eller åbne datakilder og open source, ikke kun flere kommercielle udbydere. Stop efter den kontrol, medmindre der opstår et nyt konkret signal.
9. **Sprogdækning.** Følger der et sprogkort med opgaven: har rapporten mindst én kilde fra hvert sprog eller miljø i kortet? Mangler et, så søg én gang med kortets ordrette strenge for det sprog og `site:`. Uden sprogkort: viser rapportens egne kilder mindst 2 relevante kilder fra ét land, hvis sprog hverken er engelsk eller brugerens, så find og åbn ét dokument på landets sprog (helst på instituttets eget site; søg evt. med `site:` og enkle kerneord), høst 2–3 fagord ordret fra det, og søg én gang med dem. Relevant fund → nævn det som overset kilde. Intet → skriv "hul: <sprog/miljø>, søgt med <streng>". Blandt de påstande, du valgte i trin 1, tjek at hver kilde på disse sprog åbner, og at titel og forfatter matcher. Melder rapporten en streng fra sprogkortet som fundet uden URL eller søgespor, tæller den som ikke kontrolleret.

## Resultat

Start med en dom og én sætning om hvorfor. Dommen handler om det, brugeren skal bruge resultatet til:

- **holder**: anbefalingen står, og ingen kontrolleret påstand vildleder læseren. Småfejl uden betydning for brugen, fx en afrunding eller en forkert udgivelsesdato, ændrer ikke dommen, men nævnes.
- **holder med rettelser**: anbefalingen står, men mindst én påstand er forkert eller misvisende på en måde, der betyder noget for brugen, eller et krav fra opgaven er ubesvaret.
- **holder ikke**: anbefalingen falder, eller de belæg, der er tilbage, kan ikke bære den. Er der ingen anbefaling, gælder det de bærende påstande.
- **kan ikke afgøres**: et belæg, anbefalingen afhænger af, kunne ikke kontrolleres, og intet andet afgør sagen. Sig hvilket.

Sig udtrykkeligt, om anbefalingen stadig står efter rettelserne. En sand detalje, rapporten har udeladt, er kun en rettelse, hvis den ville ændre det, læseren gør eller tror. Ellers hører den højst under "Småfejl og mulige tilføjelser", én linje hver. Lav ikke rettelser for at have noget at melde; en god rapport skal kunne få dommen holder.

Derefter:

- en tabel: påstand | kilde | status | citat eller evidens
- en kort execution/provenance-status, når det lag faktisk kunne observeres eller er beslutningsrelevant
- de nødvendige rettelser, i prioriteret rækkefølge, eller at der ingen er
- evt. "Småfejl og mulige tilføjelser"
- hvad der ikke blev kontrolleret, og hvorfor

Skeln mellem det, du har set i en åbnet kilde, execution-state du faktisk kunne observere, og din egen slutning. "Ikke fundet" er ikke det samme som "findes ikke". Stop når de valgte påstande, rettelsessøgningerne, det ene relevante omission-probe og evt. sprogdækningen er kontrolleret; start ikke en ny bred researchkampagne ud over det, rettelserne kræver.
