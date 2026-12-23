# Review Desk

Brug fx “Kør poetMOS Journey Verifier på denne CTA og det observerede rutespor.” Et navn vælger en opgave, og [Review Desk](../../poetmos-review-desk/SKILL.md) udfører metoden. [De tre læserroller](review-panel.md) har deres egne inputs.

## Faste fagkald

| Kald | Evidence-kind | Operation og resultat | Når belægget mangler |
| --- | --- | --- | --- |
| `claim-auditor` | `source-extract` | Del bærende udsagn op. Match aktør, omfang, tid, betingelser, modalitet og negation mod det kildeuddrag, der kan afgøre det. Lever citat, placering, status og mindste præcise formulering. | Markér udsagnet åbent og beskriv hvilken kilde der kan afgøre det. |
| `journey-verifier` | `observed-path` | Sammenlign den lovede handling med en faktisk observeret rute eller et eksplicit, kontrolleret rutespor. Vis label → destination → tilstand. Fremhæv, om tilstanden er set, afledt af kode eller stadig ukendt. | Mærk en forventning som hypotese. Brug et ufarligt rutespor eller dokumentation før en endelig dom. |
| `voice-keeper` | `approved-voice` | Sammenlign med godkendte tekstprøver og låste greb. Brug to præcise linjer til at vise en drift i fx register, syntaks, rytme eller synsvinkel. Bevar en særpræget linje. | Beskriv alene observerede egenskaber ved teksten. Lad forfatteren vælge den relevante prøve. |
| `continuity-editor` | `continuity-record` | Sammenlign hændelse, tilstand, rækkefølge, synsvinkel eller viden på to ankre. Angiv, om konflikten er med en låst regel eller et andet sted i teksten. | Rapportér kun tekstintern uoverensstemmelse eller et åbent spørgsmål. En tilsigtet anomali kan være et virkemiddel. |
| `agency-checker` | `choice-terms` | Kortlæg de mulige valg, reelle vilkår, fravalg, praktisk pris og en eventuel tilbagevej. Skeln ordlyd fra faktisk mulighed. Prioritér den ændring, der gør en afgørende konsekvens synlig før valget. | Bed om faktiske vilkår eller en rute for accept og afvisning. Hold adgang, sikkerhed og juridisk efterlevelse uden for et rent tekstreview. |
| `transfer-designer` | `verified-rule` | Brug en fastlagt regel til valg, neutral forklaring med egne ord og et nyt eksempel, hvor ordgenkendelse alene ikke giver svaret. Angiv separat scorerubrik, svar og kritisk misforståelse i facilitatornøglen. | Afgræns en hypotetisk prøve eller afvent den konkrete regel. Hold deltagerprompten fri af nøglen. |

## En pakke til ét fagkald

```json
{
  "reader_task": "Tjek hvad knappen 'Book en samtale' gør.",
  "visible": [{"id": "S1", "text": "Book en samtale"}],
  "evidence": {
    "kind": "observed-path",
    "items": [{"id": "E1", "locator": "Eksempel, CTA i HTML", "text": "Knappens href er mailto. Websiden viser ingen bookingbekræftelse."}]
  }
}
```

Kør [pakkeværktøjet](../scripts/review_packet.py) med fx `journey-verifier` som argument. Det kræver den valgte slags evidence og afviser ukendte eller dublerede felter. `locator` er det sted, belægget kan kontrolleres, fx dokument og afsnit, en testkvittering eller et bestemt trin. Pakkens validering kontrollerer strukturen. Kontrollér selv, om indhold og locator er relevante, og undlad at kopiere skjult information ind i de synlige uddrag.

Til en ny læsersession bygges en separat inputfil fra læserens opgave og det synlige materiale. Den fil indeholder ingen `evidence` eller facilitatornøgle. Svar fra forskellige reviewers samles først, når de valgte kald er færdige.

## Specialist efter opgaven

Brug Review Desk til enhver relevant redaktionel fagrolle i [paletten](palette.md) eller til en opgave, der falder uden for den. Skriv fx “Brug Review Desk som dramaturg på de to scener. Find det første sted, hvor en handling mangler en årsag, og peg på den mindste ændring.”

1. Fastlæg ud fra brugerens opgave, hvilken rolle der skal svare, hvad den skal undersøge, hvilket materiale den skal se, og hvad den skal levere. Afgræns hver rolle for sig, hvis flere bidrager.
2. Kald en relevant specialist, hvis værten gør den tilgængelig. Ellers udfører poetMOS gennemgangen selv med den valgte faglige tilgang. Angiv, om et særskilt kald fandt sted, når det har betydning for resultatet. De opgavespecifikke roller bruges gennem Review Desk. CLI-pakkeværktøjet dækker de faste kontrakter.
3. Lever de fund og forslag, materialet bærer. Peg på den kilde, afprøvning eller erfaring, der kan afgøre et konkret åbent spørgsmål. Ved repræsentation kan en specialist fx finde tekstens generaliseringer og belæg. En persons faktiske erfaring kan kun fremgå som sådan, hvis den er dokumenteret.
