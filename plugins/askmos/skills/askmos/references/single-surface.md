# Single-surface — krav og to adskilte forsøg

## Det frosne produktkrav
Brugeren bliver i én vedvarende afklaringsflade. Næste/Tilbage ændrer indhold dér uden nye afklaringsbokse eller lange fortsættelsesbeskeder i chatten. Nye spørgsmål skal, hvor fuld adaptation er bestilt, afhænge af en faktisk ny modelvurdering af brugerens svar. En slutleverance må godt være et dokument eller et normalt svar; det er ikke en ekstra afklaringsboks.

En midlertidig native kalender-popup, dropdown eller OS-vælger tilhører den samme afklaringsflade. Den tæller ikke som et nyt afklaringspanel, når valget vender tilbage til samme survey uden en ny chatbesked.

Disse er uafhængige akser: 1) én flade, 2) opgavetilpassede felter, 3) lokal betinget visning, 4) frisk modelvurdering efter input, 5) inputretur, 6) cross-surface reliability. Ingen akse beviser de andre.

## FULL_MODEL_ADAPTIVE — stadig åben gate
Kræver observeret input → ny modelvurdering → opdatering i samme flade. Et genbrugt tekst-ID alene er ikke komponentidentitet. Ingen native bridge antages ud fra ChatKit, MCP, modelnavn, en skill-læsning eller en skjult afsluttende tool-call. Mangler mekanismen, er sporet BLOCKED/UNVERIFIED, ikke globalt umuligt.

## LOCAL_FIRST_PROBE — eksplicit begrænset prøve
Brug kun dette spor, når brugeren har valgt/prøver det. Formuler kort grænsen: »Valgene tilpasses lokalt i én formular; jeg bruger de samlede svar, når du indsender.« Vis ikke en teknisk mode-menu.

Lav opgavens felter og eventuelle simple afhængigheder før første native præsentation. Næste/Tilbage validerer og flytter lokalt; de må ikke sende nye chatbeskeder. Review, rettelser og fejl bliver i samme flade. Kun den tydelige slutknap sender mål + faktiske svar én gang. Ingen foruddefineret favorit tæller som indsendt valg.

En kompakt samlet formular kan opfylde én-flade-delen, når lokal trinvis navigation ikke er tilgængelig. Den er stadig kun local-first. Omdøb aldrig lokal branching til fuld modeladaptation. Kan én flade eller rigtig slutindsendelse ikke leveres, stop prøven; opret ikke nye bokse som fallback.

## Acceptance
Brug en konkret klient/mode/version. Registrér antal vedvarende afklaringspaneler (ikke midlertidige kontrol-popups), mellemliggende beskeder, faktisk submit, tilbage/redigering, cancel og slutresultat. Frisk modeladaptation kræver særskilt før/efter-evidens med et svar, som ikke blot vælger en forberedt gren. Et lokalt browserforsøg er en referenceimplementation, ikke en ChatGPT-integration. Screenshots viser visuel adfærd, ikke nødvendigvis DOM-identitet eller intern modelkørsel.
