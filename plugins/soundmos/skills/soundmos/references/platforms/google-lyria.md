# Google Lyria adapter

**Verified public docs: 2026-09-27.** Lyria 3.5 og Lyria RealTime er to forskellige workflows. Registry: [capability-registry.yaml](../generation/capability-registry.yaml).

## Lyria 3.5 — full-song route

Det aktuelle modelkort angiver **text + image input** og audio/lyrics output. Audio reference er ikke listet som Lyria 3.5-input i dette snapshot; tilbyd det derfor ikke uden ny current dokumentation. Beskriv sangens intention, sprog/lyrics, formfunktion, instrumentroller, vokaladfærd, puls og production character i naturligt musikalsk sprog. Duration behandles kvalitativt/dateret frem for som et gammelt fast 3-minutters loft.

Lever fx en kopierbar `LYRIA 3.5 PROMPT`; brug strukturelle beskrivelser kun som guidance, ikke som universel tag-syntax.

## Lyria RealTime — steering route

RealTime er et separat eksperimentelt, instrumentalt streamingworkflow med interaktiv steering over persistent bidirectional WebSocket i den aktuelle dokumentation. Brug det til levende ændringer i musikalske parametre/retning; genbrug ikke full-song lyric assumptions eller lyrics-outputkontrakt.

Lever fx `REALTIME STEERING INTENT` med startidentitet, parametre der må ændres, preserve constraints og stop/transition-intent.

## Evidensgrænse

Officielle API-docs dokumenterer input/output og interface, ikke at modellen følger alle musikalske instruktioner deterministisk eller at brugeren har den relevante adgang. Hvis produktet ændres, genkontrollér før feature-afhængigt råd.
