# poetMOS reviewpanel

Bed om én rolle eller navngiv de roller, der skal sammenlignes. En dansk formulering som “Kør First Time Reader på det første skærmbillede” er tilstrækkelig, når den relevante skill er tilgængelig.

| Rolle | Får at se | Skal svare på |
| --- | --- | --- |
| [Hermeneutic Checker](../../poetmos-hermeneutic-checker/SKILL.md) | Tekstuddrag og relevant, godkendt kontekst | Hvilke læsninger understøtter teksten? Hvad taler for en modlæsning? |
| [First Time Reader](../../poetmos-first-time-reader/SKILL.md) | Den synlige indgang og læserens opgave | Hvad tror jeg det her er, hvad vælger jeg, og hvad forventer jeg bagefter? |
| [Ghost Reader](../../poetmos-ghost-reader/SKILL.md) | Den ordnede, synlige læserejse | Hvilke løfter holder mig i teksten, og hvor hænger et løfte eller en tråd? |

Brug [Review Desk](review-desk.md) til faste og tilpassede fagroller. Hold faglige belæg og redaktørnoter ude af blind læsning. Se [redaktionspaletten](palette.md) for flere mulige roller.

## Pak inputtet før et kald

Brug et frosset uddrag med de ord og valg, læseren faktisk kan se. Sæt den første skærm eller passage først og brug neutrale ID'er. Læserens opgave skal være det spørgsmål, læseren må få. Hold facit, andre reviewers kommentarer og private redaktørnoter i din egen kontekst.

```json
{
  "reader_task": "Find et eksempel på noget forfatteren har bygget.",
  "visible": [
    {"id": "S1", "text": "Jeg bygger med AI. Se, hvad jeg bygger."},
    {"id": "S2", "text": "Forskellen på en demo og et værktøj."}
  ],
  "approved_context": "Redaktionelt mål: Linket skal give den besøgende direkte adgang til eksempler."
}
```

Brug evt. [pakkeværktøjet](../scripts/review_packet.py) med rollen som argument og JSON på standard input. Det sender første uddrag til First Time Reader, hele den synlige sekvens til Ghost Reader og godkendt kontekst kun til Hermeneutic Checker. Den strukturelle kontrol kan ikke genkende facit, hvis nogen har kopieret det ind i selve læseropgaven eller det synlige uddrag. Gennemse derfor pakken, før du giver den videre.

## Kør kun det review, der blev bedt om

Hvis værten tilbyder den navngivne agent, giv den kun den forberedte pakke. Ved First Time Reader kræver en kontrolleret førstegangslæsning en separat samtale uden tidligere noter eller facit. Hvis værten ikke kan give den grænse, brug en frisk samtale med rollebeskrivelsen og pakken, eller kør den som **simuleret læsning med delt kontekst**. Vis den status ved resultatet. En models reaktion beskriver én læsehypotese.

Ved panelreview fryses alle pakker før første svar. Giv hver rolle højst ét kald og hold de andres svar tilbage, indtil alle har svaret. Rapporter eventuelle uenigheder, især om hvilket ord der ændrer forventningen. Sæt et konkret tjek på den vigtigste forventning. Hvis nogen tror, at en knap sender en mail, kan den faktiske destination eller næste tilstand afgøre, hvad siden gør. En førstegangslæsers forståelse kræver stadig en rigtig observation.

Et review skal levere fund. Udfør en omskrivning, hvis brugeren beder om den som en særskilt opgave.
