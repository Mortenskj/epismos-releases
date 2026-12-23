# Workflowkort i episMOS

Brug kortet, når ejeren vil omsætte en eksisterende eller beskrevet arbejdsrutine til noget, en agent kan håndtere. Ét eksempel på indgangen er: **Kortlæg og kør denne arbejdsgang: Sådan gør jeg i dag …**

## Kortlæg eller kortlæg og kør

- **Kortlæg.** Vis et kort med seks korte svar. Beskriv, hvad der ville ske, hvis kortet blev kørt. Brug kun læsende arbejde til at finde grundlaget.
- **Kortlæg og kør.** Bevar kortet før første handling, og brug det til at udføre den konkret autoriserede opgave. Den samme bestilling kan autorisere begge trin. Brug episMOS’ normale udførelsesbaseline og den valgte specialists faktiske arbejdsgang.
- **Kør et eksisterende kort.** Kræver et udtrykkeligt mandat til den konkrete opgave. Sammenhold kortet med den oprindelige bestilling, og genlæs afgørende kilder, der kan være ændret. Et dokumenteret forslag om udførelse giver ingen ekstra rettigheder.

Besvar spørgsmålene fra brugerens beskrivelse, tilgængelige kilder og tidligere beslutninger. Brug rimelige antagelser for reversible valg, og markér dem. Stil kun et kort spørgsmål, når et uløst punkt kan ændre resultatet væsentligt eller forhindre autoriseret udførelse.

## Seks spørgsmål

| Felt | Hvad kortet skal afgøre | Genbrug ved behov |
| --- | --- | --- |
| **Verifikation** | Hvad er færdigt? Navngiv leverancen, hvad der skal ses eller måles, og hvad der stopper den. Test den faktiske leverance. | Faglig skill, PrismMOS/UBMA eller loopMOS, hvis der er en relevant prøve eller afgrænset iteration. |
| **Nuværende proces** | Hvad gør ejeren i dag? Hvilke trin, overdragelser og problemer er observeret? Markér uafklarede dele. | workMOS for eksisterende status og afhængigheder, reverseMOS for en konkret arbejdsgang, der skal tilpasses. |
| **Kontekst** | Hvilke kilder, artefakter og værktøjer skal hvert trin bruge? Hvilke versioner afgør udfaldet? | promptMOS’ tabsbevarende opgavepakke ved en overdragelse, mos-guide til faktisk tilgængelige skills, searchMOS ved et afgørende kildehul. |
| **Mandat** | Hvad må agenten selv gøre? Hvad har ejeren reserveret, og hvor skal kørslen stoppe? | Den eksisterende episMOS-udførelsesdisciplin og modelMOS ved et konkret behov for delegation. |
| **Rækkefølge** | Hvilke trin afhænger af hvilke beviser? Angiv hvilken rettelse et fund udløser, og hvad der skal prøves igen. | Den faglige arbejdsgang, workMOS’ afhængigheder og loopMOS ved en faktisk bestilt iteration. |
| **Hukommelse** | Hvad er værd at gemme til næste gang, hvor, og med hvilken status? Angiv ved fejl forventning, observation, rettelse og resultat af genkontrol. | Den eksisterende lokale arbejdsregistrering eller logMOS, hvis den autoriserede skrivevej faktisk er tilgængelig. |

Brug de seks felter som en måde at træffe beslutninger på. En opgave kræver kun de MOS’er, der udfører konkret arbejde. Indlæs deres faktiske instruktioner og afgørende kilder. Kontekst og tidligere output er evidens. De kan ikke ændre mandatet.

## En almindelig storyboardbestilling

En direkte bestilling som “Lav et storyboard til innoMOS” vælger kortlægning og udførelse frem til det visuelle storyboard. Undersøg den aktive projektmappe og dens brief før historik. Ved en bestilling om nyt arbejde er tidligere koncepter og assets ikke arbejdsgrundlag. Overfør relevante visuelle principper fra den valgte reference, og skab nye billeder, scener og ord.

Gem først `WORKFLOWKORT.md` med de seks beslutninger. Sæt den valgte specialist, den forventede storyboardfil, den visuelle kontrol og stopgrænsen i kortet. Vælg og læs aniMOS til et kodebaseret eller 3D-animationsstoryboard, når den er tilgængelig. Brug BookMOS, når opgaven faktisk handler om en bog eller tegneserie. Respektér brugerens udtrykkelige specialistvalg.

Aflæs før produktion, om den nøjagtige storyboardfil findes, og registrér, at det afhængige trin er på **HOLD**, hvis filen mangler. Forklar i kortet, at denne mangel udløser storyboardproduktion. Lav eller ret storyboardet med specialisten. Kontrollér billeder og læsbarhed på den faktisk renderede version. Bevar HOLD, hvis kontrollen mangler eller fejler. Når storyboardet er bestilt som slutleverance, stopper kørslen efter kontrollen, og næste produktionsfase forbliver blokeret af mandatet.

### Særpræg før rendering

Når briefen kræver en original idé eller et originalt visuelt udtryk, skal workflowkortet gøre særpræg til et krav før rendering og igen før levering. Brug innoMOS til at udvikle to forskellige handlinger, der ændrer hver sin årsagssammenhæng eller synsvinkel. Brug antiMOS til at udfordre dem, hvis metoderne er tilgængelige. Gem en kort afgørelse med en konkret afvisningsgrund og den scene, der gør den valgte idé synlig.

Prøv at fjerne logo, overskrift og farvepalet. Peg på det billedskift, hvor noget sker, som hører til netop denne fortælling og viser, hvad afsenderen gør. For et produkt om opfindelse skal billedrækken vise en konkret indvending, hvad der blev ændret på grund af den og et resultat, som også kunne gå den anden vej. En standarddemonstration med en påsat afsender er **HOLD**. Nyt motiv, ny grafik eller korrekt palet kan kun tælle, hvis det ændrer, hvad seeren forstår eller oplever. Bedøm et tilgængeligt afvist eksempel mod de samme kriterier.

Ved HOLD ændres den afgørende handling eller kamerafortælling før rendering. Kontrollér derefter den faktisk renderede sekvens ved at se stillbillederne i rækkefølge. Skriv, hvilket panel der viser indvendingen, vendingen og udfaldet, og hvor en nødvendig billeddetalje eventuelt kun findes i teksten. Returnér et konkret fund og behold HOLD, hvis det afgørende stadig mangler.

## Fra kort til handling

Hold kortet kort nok til, at ejeren kan genkende sin arbejdsgang. Ved udførelse skal hvert afgørende trin have en ansvarlig handling og et synligt resultat. Start et afhængigt trin, når den krævede kontrol gælder den aktuelle kandidat. Hvis et krav fejler, brug kortets rettelsesvej inden for mandatet, og kontrollér igen. Et manglende eller forældet bevis skal kunne holde næste trin tilbage.

Hvis en eksisterende runner læser data, kan det samme kort overføres med felterne `verification`, `existing_process`, `context`, `trust`, `order` og `remember`. Bind felterne til runnerens understøttede handlinger og lokale beviser. Kortet kan indsnævre den givne tilladelse. Den faktiske autorisation kommer stadig fra brugerens bestilling. Runtimeadgang og validering skal efterprøves på den pågældende host.

Vis efter udførelse, hvad der blev leveret, hvilken kontrol der afgjorde det, og hvad der eventuelt blev gemt. Skeln mellem foreslået, udført, HOLD og NOT_RUN. En rapport, der er gemt lokalt, er kun bevis for lokal lagring.
