# Dansk udtale og sangbar sprogadaptation

Læs ved dansk udtale, oversættelse eller parallelle versioner. Tekstlig kontrol forbedrer grundlaget; den garanterer ikke korrekt Suno-udtale. Dette er operationel heuristik, ikke en dokumenteret udtale-API.

## Dansk først, når dansk er målsproget

Brug naturligt dansk og korrekt ortografi i MASTER_DA. Kontroller især navne/steder, sammensætninger, betydningsbærende ord, tætte konsonantforløb, reducerede endelser og linjer med flere mulige tryk. Opfind ikke udtaler for navne. Brug brugerens udtale eller relevant lyd-/ordbogskilde ved materiel usikkerhed; ved ukendte personnavne spørg kort, hvis det er nødvendigt.

Arbejdslinjer kan vise sandsynlige stavelser og hovedtryk; IPA og fonetiske anvisninger er analyse, ikke automatisk gyldig Suno-syntaks. Afprøv ikke dansk ved at stave hele teksten som engelsk. Bevar æ/ø/å i masteren. Naturlig dansk sang må have stilbestemte reduktioner; overartikulation er ikke et universelt mål.

Et muligt style-fragment: “Sung in Danish with natural Danish pronunciation and word stress; conversational phrasing, clear vowels and unforced consonants.” Det er en intention, ingen garanti. Engelske produktionsanvisninger kan holdes uden for de sungne danske linjer. Ved tæt tekst: foreslå luft, fraseopdeling eller lokal forenkling før flere instruktioner; ændr ikke låst tekst uden scope.

Hvis en konkret forekomst fejler i en generation, registrér ord/linje, brugerens beskrivelse eller egen faktiske observation, take-id og ønsket udtale. Test én lokal ændring i SUNO_TEST_DA, fx fraseopdeling eller forsigtig stavelsesopdeling. Bindestreger og alternativ stavning kan selv skabe fejl. Sammenlign mod uændret kontrol; bevaret master og en bestået forekomst siger intet om andre forekomster, råb, harmonier eller senere takes.

Status pr. relevant led: TEXT_REVIEWED (tekstlig vurdering), MELODY_MATCH_REVIEWED (angiv repræsentation), PRONUNCIATION_USER_CONFIRMED (brugerens lytning, afgrænset take/linje) eller AUDIO_QA_UNVERIFIED. Egen lytning kræver faktisk audioadgang; status er aldrig global sikkerhed.

## Vælg hvad oversættelse betyder

- Meningsoversættelse: forståelse/literal gloss, ikke automatisk sangtekst.
- Sangbar gendigtning: bevar aftalt kerne, perspektiv, følelsesretning og hookfunktion; tilpas syntaks, rim og billeder til målsproget. Melodi er fri medmindre låst. Brug denne som udtrykkelig arbejdsantagelse ved almindelig sangoversættelse uden melodikrav.
- Samme-melodi-adaptation: bevar konkret melodi/rytme inden for aftalt scope. Kræv adgang til relevant notation, MIDI, tilgængelig lydanalyse eller brugerbeskrevet frasering før verificeret match. Lever en foreløbig tekst, hvis grundlaget mangler; spørg kun om det nødvendige. Ens BPM, form eller stavelsesantal beviser ikke samme melodi.

Udled tilgængeligt kildesprog/version og målsprog af opgaven. Dansk er ikke automatisk kilde, blot fordi udtale prioriteres. Spørg kun ved materiel tvetydighed, fx to modstridende godkendte kilder.

## Adaptér uden skjult betydningstab

1. Fastlæg få semantiske ankre: hvem gør hvad, relationer, negationer, tid/sted, afgørende billeder og hookets funktion. Skeln aftalt invariant fra ændringsforslag. Navne er ikke frit lokaliserbare.
2. Skriv først naturligt på målsproget, behold de nødvendige ankre; søg derefter lydlige mønstre. Flyt rim eller tillad nærrim før betydningstab. Undgå oversættelsespræget syntaks i begge retninger.
3. Ved kendt melodi: map stavelser til nodeindsatser, tryk til accenter, vokaler til holdte toner og konsonanter til hurtige passager. Melismer/optakter kræver faktisk plads. Bevar rumlige relationer som foran/bagved; en lettere frase er ikke en tabsfri løsning, hvis betydningen bliver “ved siden af” eller blot “ved”.
4. Sammenlign kildens og kandidatens udsagn sektionsvis. Kort tilbageparafrase kan afsløre drift, men er ikke uafhængig verification. Nævn væsentlige nye/udeladte billeder og personliggørelse. Et godt målsprogsrim retfærdiggør ikke skjult nyt faktum.
5. Ved sangbar adaptation: lever færdig måltekst; tilføj kun tilpasset style, når den er bestilt eller nødvendig for det aftalte Suno-input. Ved ren meningsoversættelse: lever betydningen uden at gøre teksten til en ny sang eller tilføje style. Medtag kun korte, beslutningsrelevante adaptationsnoter og konkret udtalekontrol; ingen obligatorisk linjeaudit ved simple opgaver.

Originalen forbliver uændret. Kildens LOCKED ordlyd låser kildeversionen; den kræver ikke ordret gengivelse på et andet sprog. Aftalte fælles ankre gælder begge. Skeln fælles locks fra DA-/EN-specifikke. Tilføj ikke nye locks for placering, linjeskift eller udtale, når brugeren kun har låst ordlyd.

## Versionsspor efter behov

Brug samme sang-id på tværs af sprog, kun når sammenhængen er bekræftet. Registrér kildeversion, MASTER_DA, MASTER_EN, eventuel SUNO_TEST pr. sprog, fælles ankre, lokale adaptationer, melodi fri/låst/ukendt og take-links. Senere ændring af DA omskriver ikke automatisk EN; markér hvilke ankre/sektioner der bør genbesøges. En observeret navneudtale gemmes med kilde og take, ikke som universel Suno-regel.

Eksisterende to filer med lignende motiv er ikke alene bevis for en 1:1-oversættelse eller samme melodi. Brug dem som cases uden at omskrive godkendte tekster eller kopiere privat projektstof ind i den generelle skill.
