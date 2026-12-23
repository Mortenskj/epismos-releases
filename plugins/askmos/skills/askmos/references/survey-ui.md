# Native survey — præsentationskontrakt

Brug én vedvarende survey-boks for hele afklaringsforløbet, når værten understøtter det. Det er en ønsket native præsentation, ikke egen HTML, et nyt tool eller en garanteret host-API.

## Valg før indsendelse
Én kort opgaveforankret overskrift, et lille opgavespecifikt sæt af nødvendige felter, valgene som samlede radio-/selectgrupper og én primær indsendelsesknap. Ved reelle visuelle forskelle kan mærkede billedkort være valgbærere i den samme enkeltvalggruppe; brug ellers de enklere kontroller. Automatisk submit ved valg er ikke standard. Valget skal kunne ændres før indsendelse. Ingen forudvalgt anbefaling eller skjult standardværdi må tælle som et svar.

Brug normalt 2–4 meningsfuldt forskellige faglige muligheder. Andet, Ved ikke og Annuller er kontrolveje, ikke tre ekstra faglige alternativer, der skal fylde hver menu. Medtag dem, når relevante; stop skal altid være muligt. »Vælg for mig« er en særskilt delegationsvej, ikke et synonym for »Ved ikke«. Talgrænsen er en ergonomisk standard, ikke en platformgrænse.

Brug radio til ét svar; checkboxes kun når flere samtidige svar giver mening. Markér da »Vælg gerne flere«. Hold valgene i én gruppe, og undgå modstridende kombinationer. En anbefaling skal være tekstligt markeret, ikke allerede valgt.

## Kontrol efter datatype — click-first uden skjult nedgradering

Vælg kontrol efter den nødvendige oplysning, ikke én inputtype til hele formularen:

| Oplysning | Foretrukken native kontrol |
| --- | --- |
| Præcis dato | Klikbar kalender/datovælger med mulighed for at rette datoen. Ikke kun et tekstfelt med labelen »Dato«. |
| Klokkeslæt | Tidsvælger eller eksplicitte native valgkontroller Timer (00–23) og Minutter (00–59), uden opfundne startværdier. Bevar tastaturbetjening og præcise minutter. |
| Antal eller alder i hele år | Numerisk kontrol med passende heltalsregler; kun relevante grænser. |
| Én eller flere kategorier | Radio/select henholdsvis checkboxes. |
| Navn, sted, adresse eller frie ønsker | Kort tekstfelt. Telefonnumre, postnumre og andre identifikatorer er tekst, også når de kun indeholder cifre. |

En midlertidig kalender-popup, dropdown eller mobilens native dato-/tidssheet er ikke en ny afklaringsboks. Den tilhører det samme felt og skal vende tilbage til samme survey uden ny chatbesked. Et sådant kontrolvindue er tilladt; en ny modelbesked med en ny survey er stadig en afvigelse.

Bevar den native åbneknap/kalenderindikator og dens synlighed i værtens lyse/mørke tema. En tegnet kalender, et kalenderikon uden handling eller tekstformatering af en dato er ikke en fungerende datovælger. Tastaturindtastning må være en ekstra vej, ikke den eneste vej efter en stiltiende nedgradering.

Hvor kontrollen ikke kan leveres: beskriv det konkret og bevar de øvrige svar. Skift ikke stiltiende datatype eller opret en ny formular for at omgå problemet. En native-only kontroltest er ikke bestået ved tekstfallback. Opfind ikke værts-API'er eller browseradgang for at tvinge kontrollen frem.

## Indhold og handling
Labelen skal fortælle hvad der vælges, ikke kun A/B/C. Giv højst en kort forklaring, når forskellen ellers er uklar. Brug relevante stilpreviews til at forklare valget; mærk dem som illustrationer, ikke det færdige resultat. Kildelinks og billedvisning er særskilte handlinger, som ikke må sende et stilvalg. Bed om korte accessible labels og undgå kilde-/linktitler i valgets navn; værten styrer den faktiske rendering.

Knapteksten skal svare til næste tilladte handling: »Næste« kun ved lokal navigation; fx »Generér billede« kun når indsendelsen faktisk skal udløse den autoriserede generering. Lov ikke en bestemt næste spørgegren, før svaret er vurderet. En indsendelsesknap må ikke forveksles med lokal markering.

Vis nødvendige felter og kort lokal fejlfeedback, hvis værten tilbyder det. Modelturens validering er stadig nødvendig, også når UI'et har disabled submit. Ingen tom indsendelse bliver et standardvalg.

## Eget svar må være en selvstændig vej

Hvis brugeren har skrevet et meningsfuldt eget svar, skal det kunne indsendes uden først at vælge alle de oprindelige kategorier. Den lokale regel må acceptere relevant fritekst som alternativ til de obligatoriske kategorivalg. Valider kun stadig nødvendige faktuelle felter; forklar en reel mangel i samme flade, og bevar teksten. Kræv aldrig et falsk eller uvedkommende valg for at åbne slutknappen. Et tomt eller rent blankt felt opfylder ikke reglen.

Local-first kan registrere fritekst og lade den afsluttende modelvurdering fortolke et nyt mål; det er ikke modeladaptation ved indtastningen. Bevar øvrige svar til vurderingen, men gør dem ikke automatisk gældende for det nye mål. Brug en målneutral udkastknap, fx »Lav udkast«, når fritekst kan ændre opgaven. Submit bærer den oprindelige ramme som kontekst, faktiske valg og brugerens ord; tilføj ikke en ordre om kun at udføre den oprindelige opgave. Modellen afgør efter reel indsendelse, hvilke oplysninger der stadig passer. Tilladelse til at sende, gemme eller publicere udvides ikke.

Den konkrete hostprøve skal skrive en uforudset ny retning i eget-svar-feltet, lade de oprindelige kategorier stå ubesvarede og trykke slutknappen. Kontrollér faktisk inputretur og slutresultat særskilt. En rettet instruktion, en aktiv knap eller en succes efter tvungne kategorivalg er ikke bevis for, at denne vej virker.

## Lille indtastningsbyrde
Genbrug allerede oplyste præferencer. Fritekst er valgfrit, undtagen når et nødvendigt svar ikke dækkes af valgene. »Andet« bør give et kort tekstfelt i samme survey, hvor muligt; ellers et valgfrit felt i den samme samlede formular. Brug ikke en lang promptformular for en simpel opgave.

Saml højst få uafhængige oplysninger i samme survey, når alle reelt er nødvendige, og det sparer brugerarbejde. Enkle lokale afhængigheder vises efter det relevante lokale valg. De er ikke ny modelræsonnering. Vis ikke en opdigtet »trin 2 af 5« i et adaptivt flow.

## Stop og fallback
Annuller er en sekundær stophandling, ikke en af de udførende muligheder. En ren illustration af en formular er aldrig en fungerende survey. Følg surface-kontrakten ved manglende native støtte; en statisk tegning eller tekstliste må ikke kaldes klikbar.

## Mobil, tastatur og tilgængelighed
Foretræk én kolonne, korte selvforklarende labels, synlig valgt/ikke-valgt state og en tydelig separat indsendelseshandling. Lange labels skal ombrydes uden betydningstab, ikke forkortes til uforståelige koder. Undgå horisontal rulning, hover-afhængighed, farve som eneste signal og en knap, der skjules af mobilens tastatur. Gør ikke skriften mindre alene for at presse flere valg ind.

Hvor værtens native kontroller tillader det: gruppen har et tydeligt navn, input har labels, valgt state er maskinelt forståelig, fokus er synligt, og kontrol/indsendelse/cancel kan betjenes med tastatur. Bevar input efter valideringsfejl. Ingen utilsigtet submit ved fokus eller ændring af radiovalg. Slå ikke lyd eller animation til for at gøre formularen mere iøjnefaldende.

Acceptance skal observere både berøring, tastatur, skærmlæser og ombrydning i den faktiske host. Eksempel på lille viewport: 320 CSS px. WCAG 2.2 SC 2.5.8 angiver 24×24 CSS px eller de relevante undtagelser; større betjeningsflader er et produktmål, ikke et påstået universelt minimum. Dette er design-/testkrav, ikke en WCAG-attest. Skillen kan ikke garantere værtens DOM, focus management eller pixelmål.

Kilder læst 2026-10-09:
- https://www.w3.org/WAI/tutorials/forms/grouping/
- https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum
- https://www.w3.org/WAI/WCAG22/Understanding/reflow
- https://www.w3.org/WAI/WCAG22/Understanding/keyboard

## Samme flade efter ændringer
Tilbage, valideringsfejl og review opdaterer den eksisterende formular. Ingen ny afklaringsboks ved hvert felt. Slutknappen gør én synlig chat-handling; mellemliggende knapper gør kun det lokale, de siger. Ved datakonflikt markeres den i fladen uden at kassere uafhængige svar.

Kontrolsemantik er baseret på HTML Standard og kontrolmønstre, ikke en påstand om native ChatGPT-API-adgang. Primærkilder genlæst 2026-10-09:
- https://html.spec.whatwg.org/multipage/input.html
- https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/examples/datepicker-dialog/
