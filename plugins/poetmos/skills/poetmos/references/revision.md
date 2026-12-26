# Redaktion med kontrollerede ændringer

Brug denne arbejdsgang, når et indgreb skal bevare afgørende ord, figurfakta, et produktløfte eller en godkendt passage. En enkel sprogrettelse kan leveres direkte.

## Find det sted, der ændrer læsningen

Læs scenen, forklaringen eller rejsen som en række beslutninger. Vælg det konkrete sted, hvor noget skifter for læseren. Hvad kan læseren se, hvad vil de med rimelighed slutte, og hvilken handling eller forventning kan følge? Skeln mellem ønsket virkning og et observeret svar.

Bevar formålet, tekstens særlige stemme og det, brugeren har låst. Ved et reelt redaktionelt valg kan to forslag afprøve forskellige greb. Flyt fx oplysningen frem i den ene version, og lad læseren selv opdage den gennem et tydeligt spor i den anden. Hold det afgørende faktum fast. Angiv for hvert forslag den forventede gevinst, hvad teksten kan miste, og hvilken observation der kunne ændre dit valg. Anvend kun den valgte version. Ved ændring af disposition eller kronologi skal den strukturelle ændring kunne ses, før du går til lokal redigering.

## Skil redigering, kildekontrol og anvendelse ad

1. Frys teksten og grænserne før forslag. Brug stabile blok-ID'er, angiv redigerbare blokke og kopier ordrette fraser, der skal bevares. Bevar brugerens snapshot separat fra modellens forslag. Forslag uden for scope kan gives som noter.
2. Lever den nye ordlyd og det præcise sted, den skal erstatte. Vis belæg for ændrede, beslutningskritiske udsagn. Læs også den nye påstand sammen med de sætninger, der bliver stående. Et uændret forbehold kan stadig modsiges af en ny sætning. Når belægget mangler, hold den påstand åben og giv resten af redigeringen.
3. Kontrollér den lokale ændring mod snapshot. Hvis Python er tilgængelig, kør værktøjet nedenfor. Ellers giv en ordret før/efter og markér den maskinelle kontrol som ikke kørt. Aflever ved behov et kort ændringsnotat med tekststed, ændring, belæg og det, der stadig står åbent.

## Lokal kontrol

[verify_revision.py](../scripts/verify_revision.py) tager UTF-8 JSON på standard input og returnerer resultat på standard output. Det skriver ingen filer. Vælg `snapshot` for at validere original og scope og få en hash. Vælg `apply` for at få den reviderede tekst som preview. Kør fx `python3 -B scripts/verify_revision.py snapshot < snapshot.json` fra poetMOS-skillens mappe. PowerShell understøtter ikke `<`, og en pipe kan ødelægge æ, ø og å. Brug `cmd /c "python -B scripts/verify_revision.py snapshot < snapshot.json > resultat.json"`, med begge pile inden for anførselstegnene.

```json
{
  "blocks": [
    {"id":"B1","text":"Læs her. Prøven ændrer ingen indstillinger."},
    {"id":"B2","text":"Vælg, hvor reglen skal gælde."}
  ],
  "editable":["B1"],
  "protected":[{"block":"B1","text":"Prøven ændrer ingen indstillinger."}]
}
```

Send `apply` et objekt med det **oprindelige** objekt under `snapshot`, den returnerede værdi under `snapshot_sha256` og listen under `edits`:

```json
[
  {"block":"B1","before":"Læs her.","after":"Se, hvor reglen gælder."}
]
```

Kopier hash fra værktøjet. Den dækker også blokrækkefølgen og de erklærede grænser. Hvert `before` og hver låst frase skal findes præcis én gang i sin blok. Brug et længere, entydigt anker ved gentagelser. Hvis en ændring skaber endnu en forekomst af en låst frase i samme blok, afvises hele forslaget, så den oprindelige lås kan bruges i næste revision. Det samme sker, hvis nye tegn vokser sammen med låsen, fx når `40 kr.` bliver til `140 kr.` Kontrollen ser på ciffer, fortegn, valutategn og bogstaver lige op ad låsen. Den forstår ikke betydning: et tilføjet "ikke" foran låsen skal redaktøren selv opdage. En indsættelse bruger eksisterende ord som anker. En sletning bruger tom `after`. Ved modstridende forslag vælger redaktøren, før forslagene anvendes. Tom ændringsliste giver originalen. Værktøjet afviser hele sættet, hvis et indgreb bryder scope, overlapper et andet eller rammer en lås.

En snapshot må indeholde højst 64 blokke og 64 låse. Hver blok må fylde op til 16.000 tegn. Send højst 64 ændringer og 1 MiB JSON ad gangen. Del store værker i relevante udsnit.

`TEXT_ONLY` er en kvittering for præcis anvendelse og bevaret ordlyd i låste dele. Faglig dækning, litterær virkning og brugerforståelse har hver deres kontrol. Værktøjet kan heller ikke afgøre, hvem der har godkendt snapshot og scope.
