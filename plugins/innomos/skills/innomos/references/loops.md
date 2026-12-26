# Bounded loops på D/X/T

## Hvad brugeren bestiller

“Kør 5 loops på [problem]” betyder 5 runder med D, X og T i hver, ét kort pr.
arm pr. runde: 15 armkørsler. D's drøm og realisering er to faser i én arm,
og deres forbrug tælles sammen. Et andet kandidatantal/budget kræver en
eksplicit plan før generation; skjul ikke en tredobling af et samlet budget.
N er et arbejdsbudget, ikke et dokumenteret optimalt antal.

Ved sammensætning med loopMOS ejer innoMOS loop-enheden. loopMOS
superviserer de samme N runder; hver indeholder D/X/T. Der oprettes ikke
3N ydre loops eller et ekstra N-loops-forløb pr. arm. Angiv én ejer før start.
Brug værtsmodellen og enkle kodechecks først. Et andet modelvalg kræver et
konkret kapabilitetshul og et budget; et ekstra modelkald er ikke i sig selv
bedre evaluering. Registrér valgt/effective model og faktisk forbrug separat.

Modellen/værten udfører generation, research og tests. Pluginen har ingen
baggrundsproces, model-API eller automatisk scheduler. Med Python og filer
bruges [controlleren](../scripts/loop_control.py), som håndhæver tælling,
rækkefølge, filintegritet og indberettet kravdækning. Uden dette værktøj bruges
samme ledger inline, mærket **PROTOCOL_ONLY**. Opfind aldrig en filkvittering.

## Før første runde

Frys problem, ønsket effekt, navngivne hårde krav, kildepakke og målemetode.
Registrér valgt model/indstillinger; backend-snapshot eller temperatur, der
ikke kan aflæses, er UNKNOWN. Brug samme adgang, kriterier og budget på alle
arme. Angiv SEPARATE eller SHARED kontekst; promptroller skaber ikke isolation.
Armene må gerne være alternative metoder i samme chat. De iterative runder
har fælles historie inden for hver arm og er ikke uafhængige forsøg.

Standard pr. arm pr. runde: ét kandidatkort, højst 1.200 whitespace-enheder i
serialiseret artefakt+kvittering og højst 8 indberettede værktøjskald. Det er
praktiske loftværdier, ikke optimale forskningsparametre. Input, alle D-faser,
søgning, tests og overhead indgår i faktisk forbrug, når de kan måles. Ukendte
tokens/kald/tider rapporteres UNKNOWN; controllerens selvrapporterede budget
er ikke en host-måling. Højst 20 runder pr. ledger; større anmodninger deles
eksplicit i checkpoints med det samlede brugerbudget bevaret.

## Udfør runde 1..N, arm D → X → T

1. **Indlæs** fælles brief/kilder og kun egen arms tidligere kort, kvittering
   og feedback. Nye domænefakta gemmes som separat kildepakke med tidspunkt
   og gives til alle arme fra næste runde. Ingen deling af andre armes
   løsningsforslag under generation. Hvis konteksten allerede indeholder dem,
   deklarér SHARED; lov ikke blindhed.
2. **Udforsk og realisér** med det valgte greb. D skriver først barnets scene ud
   fra problem/effekt og fryser den med `dream`; realiseringen får derefter krav,
   kilder og feedback. Scenen skal stå uændret i kortets `design.dream`. En kendt
   mekanisme er tilladt. Runder 2+ skal forklare hvilken faktisk observation
   der medførte revision, nyt mekanismevalg eller en bedre test.
3. **Frys** kort og eventuel prototype før evaluering. Registrér parent-ID
   fra egen arms seneste slot og `feedback_used`. Nye ledgers kræver også
   `feedback_digest` fra `next.previous_feedback_digest`, uændret kopieret.
   Hashen binder referencen, ikke om feedbackens indhold er forstået.
   I v2 og v3 stopper NOT_RUN yderligere generation/EXECUTED i denne ledger.
   Forklar blokeringen; en manglende kandidat kan ikke forbedres.
4. **Kontrollér** kendt teknik og ALLE faste krav. Brug relevante kilder,
   beregning, kodetest eller autoriseret fysisk test. Knyt PASS/FAIL til
   faktisk kvittering; UNKNOWN og NOT_RUN bliver stående. Selvvurdering er
   tilladt som svagt signal, aldrig som dokumenteret måling. Evaluer den
   konkrete mekanisme, ikke dens fortælling eller metodeetiket.
5. **Gem** kvittering, omkostning og kort feedback: hvad måltes/fandtes, hvad
   fejlede/er ukendt, og næste mindste test eller mekanismeændring. Efter
   fiasko er revisionen næste aftalte runde, ikke en tavs ekstra kandidat.
   Højst én teknisk retry ved et værktøjsnedbrud; gem begge forsøg og forbrug.
6. **Checkpoint** efter hver arm. Kun tre EXECUTED arme afslutter en runde;
   FAIL i en udført test er stadig udført arbejde. NOT_RUN er ikke udført.
   Gentag ikke et succesfuldt slot ved genoptagelse, og slet aldrig fejlslagne
   versioner. Et loop er generation→realisering→kontrol→feedback, ikke en
   omskrivning af det samme svar fem gange.

## Stop, genoptag og slutresultat

Stop ved N, brugerstop, konkret værktøjsblokering eller budgetgrænse.
Ingen automatisk ekstra runde. Ingen falsk komplet status ved afbrydelse.
Bevar pending artefakt; genoptag kontrol af den, før næste generation.
Ændret brief eller budget kræver en ny ledger med eksplicit relation til den
gamle. Ved stilstand skift den begrundede test/mekanisme inden for næste slot;
pad ikke resultatet med tomme runder. En stopgrund før N giver PARTIAL.

Gem én tabel med alle 3N slots, arm/round/parent, udført/NOT_RUN, vigtigste
måling, kendt teknik, ukendt og faktisk forbrug, og vis den, når den ønskes. Bevar alle kort; sammenlign
slutpuljen efter samme mekanismegruppering. Vis bedste næste handling, også
“drop kandidaten”. Teknisk kvalifikation og forskel fra kendt teknik opgøres
separat. Antal loops, filchecks eller værtskorrekthed beviser ingen metodegevinst.

## Controller, når fil/Python-adgang findes

Læs scriptet før første udførelse. Brug en ny lokal run-mappe, én skriver,
og behold alle artefakter/kvitteringer/evidens under denne mappe. Scriptet
kalder ingen modeller, foretager ingen søgning og kører ingen kandidattests.
Det hasher allerede gemte filer og kontrollerer indberettede statusværdier.
Det kan ikke afgøre om en evaluator har løjet, om feedback faktisk er fulgt,
eller om en fysisk test er korrekt. Hashes er integritetschecks, ikke attest.

`brief.json` har `problem`, `effect`, `requirements` (ID→tekst) og
`source_packet` (læste kilder med URL/scope/tid). Gem model/indstillinger
som supplerende brief-felter. Eksempel:

```json
{"problem":"Lossless integers","effect":"Smaller stored data","requirements":{"exact":"Exact round trip","size":"Include all metadata"},"source_packet":[]}
```

Kør med controllerens faktiske absolutte sti som `CONTROL` og en absolut
run-sti som `RUN`. Er Python anderledes navngivet på værten, brug dens
eksisterende runtime; installér ikke en ny uden mandat.

```text
python CONTROL init RUN/state.json RUN/brief.json --rounds 5 --context SHARED
python CONTROL next RUN/state.json
python CONTROL dream RUN/state.json RUN/R001-D.dream.txt    # kun D, før kortet
python CONTROL freeze RUN/state.json RUN/R001-D.card.json
# Værten udfører først nu de aftalte tests og gemmer deres output.
python CONTROL record RUN/state.json RUN/R001-D.receipt.json
python CONTROL status RUN/state.json
```

Nye ledgers er v3: præcis feedbackreference, og D's drøm fryses i sit eget trin.
Eksisterende v1- og v2-ledgers genoptages med deres gamle regler; v1 vises som
`LEGACY_TEXT_ONLY`; de bliver
ikke tavst opgraderet til stærkere evidens. Gamle resultater bevares.

`next` angiver slot, phase, parent, `previous_feedback_digest` og egne tidligere filer. Gentag freeze og
record for dette slot indtil `next` er null. `phase=DREAM` betyder, at D's scene
skal skrives i en ren tekstfil og fryses med `dream`, før kortet laves. Den må højst
fylde halvdelen af ordloftet. `phase=RECORD` betyder, at kortet
allerede er frosset; fortsæt kontrol, og overskriv det ikke.

Artefakt før freeze:

```json
{"id":"R001-D","parent_id":null,"feedback_used":null,"feedback_digest":null,"decision":"EXPLORE","mechanism_delta":"Undersøg heltalsrepræsentation med al metadata","design":{"dream":"En fjollet scene"},"card":{"mechanism":"Konkret mekanisme","retained_lost":"Bevaret/tabt","test":"Aftalt test"}}
```

`design` er metodeartefaktet; D kræver `dream`, ord for ord som den frosne scene. Det neutrale `card` følger
core-felterne. Senere runder kræver samme arms forrige ID, `feedback_used`
og `feedback_digest`. V2 og v3 kræver `decision`: EXPLORE/REVISE med
`mechanism_delta`, eller VERIFY med `no_change_reason` og en ny `check_id`.
VERIFY-kvitteringen bruger samme ID i `evaluation_id` og mindst én ny
evidensreference. Det håndhæver referencer, ikke om testen er sand/relevant.
Kvittering efter faktisk kontrol (alle brief-krav skal være med):

```json
{"id":"R001-D","status":"EXECUTED","requirements":{"exact":{"status":"PASS","evidence":"R001-D.test.txt","detail":"Målt roundtrip"},"size":{"status":"UNKNOWN","evidence":null,"detail":"Metadata ikke målt"}},"prior_art":{"status":"UNKNOWN","sources":[],"difference":"Ingen dækkende afsøgning"},"feedback":"Roundtrip virker; mål metadata i næste runde.","usage":{"tool_calls":1,"tokens":null,"wall_seconds":null}}
```

Brug kun denne PASS, hvis testen faktisk blev kørt og filen indeholder dens
kvittering. `prior_art.CHECKED` kræver læste kildehenvisninger, men giver ikke
patentnyhed. Udfør aldrig en modelgenereret kodefil uden først at gennemlæse
den og afgrænse dens adgang. For en udeladt arm:

```json
{"id":"R001-D","status":"NOT_RUN","reason":"Konkret blokering"}
```

Ingen freeze er nødvendig for et helt udeladt slot. Brug ikke NOT_RUN til at
skjule udført forbrug: bevar eventuel pending kandidat og ekstra runtime-log.
En v2- eller v3-ledger med NOT_RUN vises BLOCKED indtil planen lukkes som PARTIAL.
Løsning af blokeringen kræver en ny relateret ledger med det resterende
aftalte budget; tidligere NOT_RUN omskrives aldrig. V1 bevarer gamle regler
med tydelig legacy-status. Et afbrudt checkpoint uden blokering er IN_PROGRESS
og skal præsenteres som delvist udført. `qualified` i controlleren betyder kun,
at alle indberettede tekniske krav er PASS; det siger intet om opfindelsesnyhed.
