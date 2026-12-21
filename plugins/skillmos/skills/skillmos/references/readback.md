# Read-back: bevar det indsendte, ikke blot en gyldig pakke

Brug efter en faktisk autoriseret Creator-create/update eller ved en bestilt
inspektion af bevarede read-back-data. En lokal pakkekontrol alene sammenligner
ikke den gemte plugins metadata med brugerens tilsigtede metadata.

## Tre forskellige spørgsmål

1. **Inputpakke:** er vores komplette kandidat sikker, sammenhængende og dækkende?
   Brug package_skill.py som hidtil; input-overlayet skal være synkroniseret.
2. **Read-back:** matcher de faktisk tilgængelige filer den tilsigtede kandidat,
   inklusive ophav, prompts, references og forventede Skills?
3. **Hostadfærd:** blev write udført, og indlæses/anvendes metoden? Kun faktisk
   værktøjssvar og relevante hostforsøg kan besvare disse spørgsmål.

Bevar kandidatarkivet før write. Ved en delta-update skal forventningen være
**hele slutpakken** efter patchen, ikke delta-ZIP'en alene. Udeladte filer skal
fortsat være med i forventningen. Bevar den faktiske write-kvittering separat.

## Læs konsistent og sammenlign præcist

List filer først; læs kun eksakte returnerede stier. Følg next_offset og læs
nødvendig tekst i batches. Samme plugin-ID/current_release_id skal gælde alle
batches. En ufuldstændig listing betyder ikke, at en Skill mangler. En faktisk
observeret ændring rapporteres dog straks, selv om et andet dokument er ulæst.
Ved release-skift: genlæs baseline; sammenbland ikke forskellige releases.

Sammenlign hele den effektive metadata, ikke kun name/version. Bevar string/array,
rækkefølge og alle starterprompts. Root extensions.com.openai vælges som helt
objekt uden udfyldning fra fallback. Kontrollér også et bevaret fallback særskilt.

I fire bevarede Creator-forsøg fra 2026-10-07 blev author/developer ændret og en
email tilføjet. Derfor skal **ophav og tilføjede personoplysninger altid fremgå
som afvigelser**, ikke som automatisk godkendt normalisering. De oprindelige
Skill-filer var uændrede. Dette er en dateret case, ikke en universel platformregel.
En efterfølgende reparation kræver dækkende mandat og et friskt release-guard.
Foretag ikke automatisk et ekstra write for at skabe en grøn status.

Én lille repræsentationsforskel kan registreres særskilt: manglende capabilities
mod capabilities: [] i et **ignoreret compatibility-overlay**, mens root-inline
findes. Rå forskel og regel vises stadig. Undtagelsen gælder ikke valgt root,
null, ikke-tomme arrays, ophav, email, prompts, integrationsfelter eller filbytes.
En hostgenereret fallback må kun accepteres efter komplet indholdssammenligning.

Hvis et ikon eller en anden binær fil kun står i listen, er dens byteparitet
UNVERIFIED. Hent et komplet arkiv ved behov og bind det til samme aktuelle
release. Et filnavn og en størrelse alene er ikke hashparitet.

## Valgfri lokal comparator

Læs [verify_readback.py](../scripts/verify_readback.py) før brug. Den bruger
standardbiblioteket og den medfølgende package_skill.py; den kalder ingen
kontotools og eksekverer ingen mål-Skill-scripts. Ingen ny installation kræves
for tekstsammenligningen. Python er ikke et krav til selve metodeanvendelsen.

```sh
python /sti/til/verify_readback.py expected-plugin.zip capture.json \
  --plugin-id faktisk-plugin-id --release-id faktisk-returneret-release \
  --expect alpha --expect beta --expect gamma
```

`capture.json` er det faktiske get_plugin_files-resultat, eventuelt omsluttet af
result. Flere kald samles som et objekt med batches; hvert element har det
faktiske offset og response. Gem selv responserne med værtens understøttede
værktøjer. En konstrueret capture bliver aldrig en rigtig hostkvittering.

Ved behov tilføjes --observed-archive med en komplet ZIP eller mappe samt
--archive-release-id fra det faktiske arkivsvar. Arkivets inventory og tekstbytes
skal matche læsekaldet. For en eksisterende plugin kan --expected-context pege
på en JSON med faktisk før-write scope/discoverability/workspace_id. Værdierne
er et sammenligningsgrundlag, ikke adgang eller samtykke. Uden dette grundlag
hedder context_status NOT_RUN; rutinemæssige scope-spørgsmål er ikke nødvendige.

Resultater:
- PASS / exit 0: alle krævede **lokale sammenligninger** bestod.
- FAIL / exit 1: observeret drift eller ugyldig capture/identitet.
- UNVERIFIED / exit 3: nødvendige filer, pagination eller context mangler.

Delstatusser og rå forskelle bevares. Nye private feltværdier gengives ikke i
standardrapporten; paths, typer og hashes identificerer afvigelsen. Rå captures
kan indeholde persondata og holdes uden for runtimepakken og offentlige downloads.

En lokal capture kan være forkert eller fabrikeret. PASS attesterer derfor ikke
proveniens, Creator-accept, faktisk write eller native indlæsning. Læs værktøjets
oprindelige svar og bind det til resultatet. Historisk replay er ikke et nyt
hostforsøg. En manglende read-back må ikke udløse gentaget publication.
