# Epistemisk audit og A/B-afprøvning

Afgrænset searchMOS-tilpasning af Prism-principperne og MOS Methods' UBMA-logik. Ikke Full UBMA, ikke en komplet Prism-runtime og ikke dokumentation for forbedret research. Brug kun de dele, opgaven kræver. Den stille kontrol i `SKILL.md` er standard; denne fil bruges ved eskalering.

## Vælg evidens efter spørgsmålet

- Beskrivende: Hvad er faktisk observeret, med hvilken måling og i hvilken population?
- Kausalt: Hvad adskiller effekten fra confoundere og alternative forklaringer?
- Forudsigende: Holder metoden på nye data, og hvad er usikkerheden?
- Normativt: Hvilket mål og hvilke værdier begrunder anbefalingen? Fakta alene vælger ikke målet.
- Fortolkende: Hvilken kontekst og hvilke konkurrerende læsninger støtter fortolkningen?

Brug kategorierne som hjælp, ikke som obligatorisk filosofisk taksonomi. Vægt kilder efter deres relevans for påstanden. En officiel specifikation kan afgøre et formatkrav; faktisk adfærd kræver observation; en kausal effekt kræver egnet design. Hverken aktualitet, prestige eller antal enige kilder afgør dette alene. Fravær af officiel leverandørbekræftelse er ikke i sig selv evidens imod en observeret eller reproducerbar fejl.

## Evidenskæden må ikke kollapse

Hold disse lag adskilt, når de er relevante:

`tool execution → retrieval → source → claim → coverage → conclusion`

Et signal må kun besvare det spørgsmål, det faktisk måler. En statusindikator viser UI-state, ikke nødvendigvis backend-årsagen. En færdig rapport dokumenterer et output, ikke automatisk retrieval. En gyldig URL dokumenterer en kilde, ikke at citationen støtter claimet. Korrekte citationer dokumenterer ikke, at kandidatfeltet er komplet.

Hvis et researchværktøj eksponerer search counts, source history, citations eller anden execution-state, registrér den som observeret evidens. Hvis den mangler eller modsiger outputtet, klassificér execution/retrieval som PARTLY OBSERVED eller UNKNOWN; antag hverken “ingen search skete” eller “alt fungerede”.

## Én afgrænset kontrol

1. PHASE: Afklar om opgaven er discovery, decision, build, verification, hardening eller execution, og hvad succes betyder.
2. RED: Formulér den stærkeste plausible grund til, at den foretrukne konklusion fejler. Kræv mekanisme, konkret grundlag og materiel konsekvens. Kontroller først, om alarmen skyldes din egen manglende viden. Rapportér »intet materielt RED-fund identificeret«, hvis tærsklen ikke er opfyldt.
3. GAPS: Skeln KNOWN, INFERRED, UNVERIFIED og UNKNOWN for afgørende påstande. »Ikke fundet« er ikke det samme som »findes ikke«. Kildens konklusion er ikke automatisk et målt faktum; markér også, om kun abstract/metadata kunne læses.
4. UPDATE: Hvilken ny evidens ændrer antagelsen eller prioriteringen? Ingen ny evidens betyder, at øget selvsikkerhed ikke i sig selv begrunder opdatering.
5. CONSEQUENCE: Behold, ændr, test eller stop det, evidensen tilsiger. En teoretisk fejlmulighed alene skal ikke blokere en billig, reversibel afprøvning.
6. GREEN: Angiv hvad der overlevede udfordringen, med de nødvendige forbehold.
7. NEXT MOVE: Vælg den handling, der giver størst beslutningsværdi i forhold til tid og omkostning. Stop auditten; begynd ikke rekursive kritik-runder.

På konsekvensfulde afgørelser: kontroller også den stærkeste indvending mod din egen RED-vurdering mod en kilde, beregning eller faktisk observation. En anden formulering fra samme model er ikke en anden evidenstype. Manglende ekstern kontrol skal fremgå, når den begrænser konklusionen. Vis afgørende begrundelser og evidens, ikke en påstand om adgang til interne tankeprocesser.

## Omission

Brug omission-proben i `SKILL.md` (»Før levering«, punkt 4). Citation support og omission-dækning er to forskellige kvalitetsmål: korrekte citater viser ikke, at kandidatfeltet er komplet.

## A/B kun ved en faktisk sammenligningsopgave

Fastlæg før kørsel spørgsmålet og den ene ændring, der testes. Brug arkiveret A-materiale; kald ikke en rekonstrueret baseline identisk.

- Brug samme opgave, modelindstilling, værktøjsadgang og budget i friske separate chats. Notér versioner og faktisk indlæsning, når værten eksponerer den. Hvis baseline ikke kan isoleres, rapportér konfunderingen; kald ikke løbet kontrolleret.
- Med fast kildepakke måles syntese/kildebrug. Med levende søgning måles den samlede arbejdsgang; forskellig retrieval og tidspunkt kan påvirke resultatet. Gem tilgængelige kilder og outputs, og overfortolk ikke årsagen til forskelle.
- Én kørsel er én stikprøve: med levende søgning varierer kildeudvalget kraftigt mellem identiske kørsler. Brug fast kildepakke, eller mindst tre kørsler pr. arm. Mål linkstatus med et eksternt værktøj, ikke med modellens egen påstand om at have kontrolleret.
- Definér vurderingen før svarene: korrekthed af afgørende påstande, om citationer understøtter dem, bevarelse af korrekte forbehold, omission-dækning, unødig abstention samt tidsforbrug og praktisk nytte. Længde og selvsikkerhed er ikke kvalitetsmål.
- Brug både opgaver med reelle problemer og positive kontroller. Vurder svar blindt for betingelsen, hvor muligt, mod kilderne. En models vurdering skal kildekontrolleres; modelenighed er ikke facit. Notér kompromitteret blindhed.
- Lås outputs før vurdering. Ingen udvælgelse af bedste rerun. Ved flere cases: variér rækkefølgen, rapportér alle resultater og afgræns konklusionen til den testede fordeling. En enkelt parvis test er en screening, ikke generel effekt.
- Brug udviklingscases til ændringer og nye cases til efterprøvning. Ændr ikke regler eller thresholds efter at have set eval-resultaterne og kald det samme test.

Red Before Green i hardening betyder først at demonstrere den konkrete fejl på uændret materiale, dernæst den mindste rettelse og en kontrol for nye skader. Gem den oprindelige fejl. Hvis den ikke kan reproduceres, er den fortsat en hypotese; opfind ikke et RED-resultat. Adskil dette fra en prompts RED/GREEN-prosa.

En B-sejr over A er ikke i sig selv en kausal guard-korrektion. En sådan påstand kræver forkert før-svar, faktisk dokumenteret intervention, korrekt efter-svar og ingen tab af tidligere korrekt information. Registrér også unødvendige indgreb og reparationer uden nytte. Denne plugin har ingen ekstern guard.

Hvis friske chats, nødvendige værktøjer eller vurderingsgrundlag mangler: lever en konkret testplan og markér kørslen NOT_RUN. Opfind aldrig scorer, receipts, blindhed eller automatisk læring. Ved faktisk test: gem hvad værten og brugerens mandat tillader; ellers aflever materialet i chatten. Ingen permanente metode- eller pluginændringer uden brugerens mandat.
