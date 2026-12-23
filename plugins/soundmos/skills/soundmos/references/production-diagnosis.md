# Produktion og diagnose

Grundlag: E s. 8–26, 34–39, 44–45. Rækkefølger/kæder er heuristikker; klipning, støj, hård tuning og unaturlige rum kan være intentionelle.

## Fejllag som hypoteser

Start med observeret symptom og faktisk materiale. En årsag er en hypotese, indtil evidensen skelner den fra alternativer.

Skeln faktisk brugerfeedback fra simuleret feedback i en demonstration. Ingen af delene er egen lytning; en simulation dokumenterer kun arbejdet med scenariet. Uden tidligere tekst/style kan du vurdere den aktuelle kandidat, men ikke verificere en forbedring eller et overholdt ændringsscope. Ved faktisk revision: behold før-versionen i samtalen og sammenlign ændrede passager; opfind ikke en manglende original.

| Hypotese | Mulig støtte | Mindste informative handling |
| --- | --- | --- |
| Sang/komposition | Uklart hovedudsagn, svagt motiv, manglende sektionsfunktion | Kort hook-/formkandidat uden nyt mix |
| Tekst/prosodi | Tvungen syntaks, stavelsesklump, gentaget fejl i samme frase | Reparér frasen og test mod samme melodiske grundlag |
| Arrangement | Dele konkurrerer i tid/register/rolle | Mute, flyt eller byt én rolle |
| Performance | Frasen mister intention/artikulation | Nyt take/comp; bevar udtryksfulde afvigelser |
| Prompt | Modstridende brief eller gentaget afvigelse på tværs af takes | Fjern konflikt eller konkretisér én rolle |
| Variation | Ét uønsket take trods sammenhængende brief | Flere kontrollerede takes før omskrivning |
| Afgrænset sektion | Resten virker ifølge observation/brugeroplysning | Separat lokal kandidat; test overgange |
| Produktion/lydvalg | Ansats, krop, karakter eller hale modarbejder rollen | Ret det relevante lag/kilden |
| Mix/master | Maskering, niveauspring, peaks eller dårlig translation | Balance/automation først; mål/lyt til problemet |
| Værktøj/adgang | Fejlmeddelelse, manglende kontrol, systematisk begrænsning | Kontroller dokumentation/adgang; stop prompt-optrapning |

Utydelig vokal kan skyldes teksttæthed, udtale, arrangement eller mix. Omskriv ikke automatisk teksten, fordi symptomet handler om ord.

## Arrangement, performance og lydvalg

Tildel roller: fundament, puls, harmoni, lead, modstemme, atmosfære. Angiv hvem der spiller/tier hvornår. Timing, register og artikulation kan adskille spektralt overlappende instrumenter. Prøv reduktion, swap eller pauser før flere lag. [E s. 16–19]

Beskriv vokal gennem register, klang, artikulation, intensitet, frasering, nærhed og forhold til andre stemmer. Bevar åndedræt, scoops, vibrato og timing, der bærer intention. Comp fraser før stavelseskirurgi. En identisk kopieret fil er ikke en ny sunget double. Tuning kan være korrektion eller karakter. [E s. 13–16]

Opdel lyd i ansats, krop, karakter og hale. Basnotens længde påvirker plads/groove. Humanisering er stilfulde relationer, ikke tilfældig timing/velocity. Brug envelope, filter, modulation eller saturation med en ønsket hørbar funktion. [E s. 10–13]

## Produktion, mix og master

MIDI er performance-/kontroldata, ikke færdig lyd. Inserts bearbejder signalvejen, sends føder parallel destination, sidechain styrer en processor. AI-separerede stems er ikke nødvendigvis originale optagelsesspor; afklar stems versus multitracks ved handoff. [E s. 8–13, 37–38]

Balance og prioritering før plugins. Undersøg arrangement/kilde før corrective EQ. Automation til lokale fokusproblemer, compression til niveaudynamik, EQ til frekvenskonflikter, reverb/delay til rum/afstand/rytme. Intet universelt vokalboost, sporpeak eller compressor-preset. A/B ved matchet niveau, så højere ikke forveksles med bedre. [E s. 19–24, 36]

Mastering omfatter samlet balance, dynamik, peaks, translation, sekvens og leveringsformat. Det erstatter ikke mixrevision ved isoleret balancefejl. Skeln sample peak, estimeret true peak, integrated LUFS og LRA. Mål ikke fra filnavn eller indtryk: angiv fil/version, metode, område og enheder. [E s. 21, 24–26]

Loudness-normalisering er afspilningsadfærd, ikke universelt leveringskrav. Tjenester kan også give mastering-anbefalinger; nægt ikke deres eksistens. Følg konkret distributør/medies krav og intention; genkontroller tal ved release. Se [release-prep](release-prep.md) og [dateret kildekort](evidence-provenance.md). [E s. 25–26]

Audio-QA efter faktisk adgang: fades, clicks, utilsigtet distortion, udtale, transitions, mono, low-end, leadfokus ved lav volumen og relevant niveaumatchet reference. Et måleresultat verificerer målingen, ikke automatisk musikalsk kvalitet. Uden lyd: hypoteser/testplan og AUDIO_QA_UNVERIFIED.

## Iteration og stop

Bevar reference-take; versionér kandidat. Notér tekstversion, style, faktisk tilgængelige settings, ændring, take-id og kriterium. Ændr helst én hovedvariabel, få hvis de hænger sammen. Gentag A/B under sammenlignelige vilkår, når årsag er vigtig; vurder hvert take separat. Skjult generativ variation og samspil begrænser kausal slutning.

Efter seks samtidige ændringer kan B foretrækkes, men én årsag kan ikke sikkert udpeges. Et bedre take er et resultat, ikke et kontrolleret eksperiment. Gå tilbage til referenceinput og isolér mest plausible ændring, hvis forklaringen er vigtig.

Ved lokal sektionsreparation: lever erstatning og placering med linje-/sektionsnavne. Beder brugeren eksplicit om hele teksten til paste, integrér rettelsen i den læste original og bevar resten; afklar en manglende original frem for at rekonstruere den. Brug tidskoder kun fra observation eller eksplicit brugeroplysning. Afprøv senere ind-/udgang, tonalitet, groove, niveau og vokalkontinuitet. Påstå ikke resten af genereret lyd bevaret uden kontrol. Stop ved tilstrækkelig løsning; genåbn kun ved nyt materielt fund.

## Eksempel: opbygning gennem roller og timing

Problem: en intim sang skal kulminere, men fuldt band fra første vers efterlader ingen kontrast. Kandidat: vers 1 klaver/puls og nær vokal; vers 2 bas under frasernes pauser og lukket hi-hat; næste omkvæd indfører backbeat, guitarens korte svar holdes væk fra leadens ord; sidste omkvæd åbner bækken og guitarregister; slutningen fjerner bandet ved frasegrænsen og lader klaver/vokal afslutte. Det samme ensemble får forskellige roller over tid. Prisen er mindre tid med fuldt rocktryk; hvis sangen skal angribe fra starten, er modellen forkert. Dette er en arrangementsskitse, ikke en garanti for Sunos indsatser. Kontrollér faktisk udvikling og overgang til slutningen ved lytning. Kopiér mekanismen, ikke denne faste sektionsopskrift.

## Referencelyd til konkret brief

Ved analyse af en reference: fastslå først, hvad der faktisk kan undersøges. Et URL, en titel, captions eller en omtale er ikke lytning til musikken. Uden audio-observation kan brugerens beskrivelse omsættes til en tydeligt foreløbig style; bed kun om relevant lyd/frase, hvis den manglende viden ændrer beslutningen.

Når relevant audio faktisk er undersøgt, angiv kilde/take og afgrænset område. Beskriv puls/groove, instrumentroller, vokaladfærd, sektionsudvikling og rum. Adskil hørt/målt, brugeroplyst, fortolket og ukendt; gæt ikke eksakt BPM, toneart eller processing. Omsæt derefter kun de ønskede mekanismer til et originalt produktionsbrief. Ingen automatisk download, upload eller rettighedsclearance følger af et referencelink.
