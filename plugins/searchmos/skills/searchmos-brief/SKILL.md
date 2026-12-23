---
name: searchmos-brief
description: "Gør en researchanmodning skarp, før den sendes til deep research eller en chat med websøgning: afklar mål og krav med få spørgsmål, find fagtermer og fagmiljøer på andre sprog, som brugeren ikke kender, og lever én kort, præcis prompt. Use when the user wants help writing or improving a (deep) research prompt, incl. finding native-language search terms."
---

# searchMOS brief

Prompt-afklaring før research under episMOS.

Formålet er én kort prompt, der siger præcist *hvad* der skal undersøges, til *hvilken beslutning*, og *hvilke krav løsningen skal opfylde* — ikke hvordan værktøjet skal søge. Skillen udfører ikke selve researchen, medmindre brugeren beder om det; den eneste undtagelse er den korte kortlægning i afsnit 2 (sprogkort).

Egen test (2026-10-02, n = 3 pr. arm, ChatGPT med websøgning): afklaringen af behov var det, der virkede (dækning af behov 3,8 → 7,0 af 7). En tungt struktureret prompt med tabel var langsom og overså den bedste gratis løsning i 3 af 3 kørsler, sandsynligvis (utestet slutning) fordi kravene blev læst som krav til hver enkelt kilde. Den korte prompt nedenfor fandt den i 3 af 3, med samme faktuelle præcision og tydeligere huller og grænser, men tog ca. 3× så lang tid som et almindeligt afsnit med behovene.

## 1. Afklar (én besked, maks. 5 spørgsmål)

Læs anmodningen og find de ubekendte, der vil ændre researchen. Spørg kun om dem, i én samlet besked, gerne med svarmuligheder og en standard ("svarer du ikke, antager jeg …"). Prioritér i denne rækkefølge:

1. **Beslutning/mål:** hvad skal svaret gøre muligt, og for hvem?
2. **Hårde krav:** budget, land/marked, tidsrum, teknik, juridiske rammer.
3. **Succes:** hvad skal være med, for at svaret er brugbart (fx pris, API, licens)?
4. **Afgrænsning:** hvad er udenfor, og hvor gamle må oplysninger være?
5. **Form:** kun hvis brugeren har et særligt behov (længde, sprog, tabel).

Spørg ikke om noget, brugeren allerede har sagt, eller som ikke ændrer resultatet. Opfind aldrig præferencer. Mangler et svar: brug standarden, eller skriv i prompten, at dimensionen er åben.

Skal sprogkortet laves (afsnit 2), så kør dets scan (trin 1) før spørgsmålene, og nævn de fundne fagmiljøer i beskeden med en standard: "Jeg fandt et stærkt <sprog> fagmiljø (<institut>); jeg tager det med, medmindre du siger andet." Spørg, om brugeren kender et institut, en forfatter eller et fagord på området; det er de bedste frø. Det tæller med i de højst 5 spørgsmål.

## 2. Sprogkort: find de fagmiljøer og fagord, brugeren ikke kender

Den afgørende litteratur kan ligge på et sprog og under fagtermer, som hverken brugeren eller du kender på forhånd. Gæt dem ikke ud fra hukommelsen: find dem i kilder. Enkle oversatte kerneord må bruges til at finde dokumenterne, men kortet må kun indeholde strenge, du har set ordret i en kilde, eller kombinationer af sådanne fagord.

**Hvornår:** ved litteraturreview, "hvad ved man om …" og anden discovery. Spring over ved et afgrænset faktaspørgsmål eller en ren produkt- eller prissammenligning, og skriv "Sprogkort: ikke lavet (grund)". Kræver websøgning; uden den laves kortet ikke, og det siges.

1. **Scan** med 3–4 søgninger på engelsk og brugerens sprog. Notér institut og land for de ca. 10 mest relevante kilder.
2. **Vælg** højst 3 sprog ud over engelsk og brugerens eget, hvert med mindst 2 relevante dokumenter (samme institut tæller). Intet sådant: skriv "Sprogkort: intet fremmedsproget miljø i scan" og gå videre.
3. **Høst ordret.** For hvert sprog: find og åbn ét relevant dokument på sproget, helst om den del af spørgsmålet, scannet dækkede dårligst, og helst på instituttets eget site eller repositorie (søg evt. med `site:` og enkle kerneord på sproget). Kopiér titel, rapportserie og nummer, 3–5 fagord fra titel eller resumé og repositoriets domæne. Søg derefter én gang på sproget med de høstede fagord, og høst titlerne på de relevante træf.
4. **Vælg og test** højst 8 strenge til kortet. Test hver med én søgning, og behold kun dem, der giver relevante træf.
5. **Notér** platforme, der ikke kunne nås (login, 403, lukkede apps).

Brug højst ca. 20 søgninger på kortet. Evidens og hvad der ikke er bevist: se `references/sprogkort-evidence.md`.

## 3. Skriv prompten

Skriv i brugerens sprog, i første person, som almindelig tekst på 80–200 ord, plus evt. sprogkort:

1. **Situation og beslutning** i 1–2 sætninger.
2. **Krav til den samlede løsning** (maks. 5). Skriv dem som krav til det, brugeren ender med, fx "værktøjet skal samlet dække både X og Y", ikke "kilder, der giver X og Y". Skriv eksplicit, at en kombination af kilder er fin.
3. **Selve spørgsmålet,** åbent formuleret: "Hvilke muligheder findes, og hvad er den bedste løsning, der opfylder alle krav?" Bed om at få den bedste fuldt dækkende løsning først, hvis den findes, og ellers den, der kommer tættest på, og hvad der mangler.
4. **Evidens:** bed om kilder og dato på priser, planer og andet, der ændrer sig, og om at uafklarede eller modstridende oplysninger markeres.
5. **Form,** kun hvis det er nødvendigt, og let: fx "kort konklusion først".
6. **Sprogkort,** hvis det blev lavet, som sidste afsnit i selve prompten (ikke kun som vedhæftet fil), højst 8 linjer: "Søg også ordret på: "<streng>", "<streng>" … og på site:<domæne>. Angiv for <sprog>, <sprog>: fundet / ikke fundet / ikke tilgængeligt." Kortet tilføjer søgninger; det erstatter ikke det øvrige søgerum.

Regler for prompten:
- **Krav gælder løsningen, ikke hver kilde.** Ellers sorteres kilder, der kun dækker en del, fra, også når de er den bedste byggesten.
- **Indsnævr ikke søgerummet** ud over brugerens krav. "Foretræk primærkilder" handler om evidens for påstande, ikke om hvilke typer løsninger der må komme med. Åbne, officielle og offentlige datakilder hører med på lige fod med kommercielle.
- **Få hårde krav.** Højst 5. Mange samtidige krav følges dårligere.
- **Ingen søgeplan, persona eller råbende ord** (VIGTIGT/SKAL). Værktøjet planlægger selv. Sprogkortet er ingen plan, men ekstra søgeord.
- **Styr længden med form, ikke med "vær kort".** Kortheds-instrukser kan koste præcision.
- **Ingen fast tabel med mange kolonner** som standard. Den gør prompten langsom og styrer mod at sammenligne enkeltkilder.
- **Ét spørgsmål pr. kørsel.** Er anmodningen flere opgaver, så foreslå at dele den.

Før levering: tjek prompten mod reglerne ovenfor, især at kravene gælder løsningen og ikke hver kilde. Ret kun konkrete brud på reglerne. Kommer risikoen fra brugerens egne krav (fx et krav, der kan lukke et legitimt søgerum), så bevar kravet og nævn risikoen i én linje under prompten.

## 4. Lever

Giv prompten i én kodeblok, så den kan kopieres. Tilføj højst fem korte linjer (plus evt. én linje om en risiko i brugerens krav, jf. ovenfor):
- Sprogkort: hvilke sprog og miljøer der kom med og hvorfor, hvad der ikke kunne nås, eller hvorfor kortet ikke blev lavet.
- Tidsforbrug: i testen tog denne prompt 11–14 min. mod 3–4 for et almindeligt afsnit med behovene. Haster det, så er behovene det vigtigste; formen kan skæres ned.
- Hvor den skal køres. Brug Deep Research, når værktøjet kan søge, eller en almindelig chat med websøgning og høj ræsonnering. Tjek retrieval for den konkrete kørsel i værktøjets eller værtens log. Kun en dækkende kvittering for samme kørsel kan bekræfte nul retrieval. Et direkte spor af retrieval for samme kørsel vejer tungere end UI-tal. Nul viste søgninger, kilder eller citater og en færdig rapport afgør ikke, om retrieval fandt sted. Markér retrieval **UNKNOWN**, hvis de afgørende kvitteringer mangler, er ufuldstændige eller modsiger hinanden. Kontrollér fortsat de kilder, der kan læses, og genkør kun udækket research, hvis den er nødvendig.
- Hårde begrænsninger, værktøjet har egne felter til (fx sites/kilder, tidsfilter), sættes dér, ikke kun i teksten. Sprogkortets domæner er ikke begrænsninger; sæt dem ikke i sites-feltet.
- Efterprøv resultatet bagefter med `searchmos-check` i en ny chat, gerne med en anden model, der kan åbne kilder. Tjek også for udeladelser: findes der en bedre løsning, svaret ikke nævner? Giv check-chatten prompten med sprogkortet.

Hvis værktøjet selv stiller afklarende spørgsmål eller viser en researchplan, så svar på dem ud fra de samme svar, frem for at gentage hele prompten.

Evidensgrundlag og hvad der ikke er bevist: se `references/brief-evidence.md`.
