# Betinget hardening og afgrænsede cycles

Denne reference er skillMOS' runtime-adapter til den læste UBMA-metode.
Den er ikke en ændring af den kanoniske UBMA, en ny top-level Skill, en
scheduler eller et krav om episMOS-/Prism-server. Brug først værtens eksisterende
værktøjer og brugerens aktuelle mandat. Modellen udfører arbejdsgangen;
en valgfri checker kontrollerer kun lokale records.

## Vælg det mindste nyttige lag

**Almindelig konvertering:** brug de normale kilde-, bundle- og pakkekontroller.
Tilføj ikke Full UBMA eller tre hardeningrunder alene fordi skillMOS er læst.

**Materiel risiko eller faktisk fejl:** brug én afgrænset kontrol efter
[Minimal UBMA](ubma-minimal-da.txt). Et fund kræver plausibel mekanisme,
konkret evidens/antagelse og en konsekvens for den bestilte opgave. Vælg
billigste afgørende test. Modelformulering og gentaget enighed er ikke verification.

**Eksplicit Full UBMA:** læs [den komplette danske runtime](ubma-full-da.txt)
og gennemfør dens syv led. Angiv manglende kilder frem for at kalde et resumé Full.
Full er ikke dokumenteret bedre end Minimal til almindelige konverteringer.
En sammenligning kræver faktiske, lige behandlingsbetingelser.

**Reparation:** kræver allerede dækkende HARDEN-/ændringsmandat. En audit kan
finde en fejl uden at autorisere en patch. CONVERT bevarer målmetoden; metadata-
rettelser er også ændringer og kræver en konkret tilladt diff. AUDIT forbliver
læse-only, også når den opdager en enkel fejl.

## Cycle-kontrakt

Standard er én runde. Når brugeren bestiller hardening/loops, afgræns et batch
på højst tre runder; større eksplicit budget opdeles synligt i batches og
bevares i et checkpoint, ikke afvises eller ændres tavst. Ingen automatisk
fjerde runde. En normal slutbruger behøver ikke vælge tekniske modes eller udfylde JSON.

Hver runde:
1. Frys aktuel kandidat, mål, scope, krav og observeret baseline-release.
2. Registrér konkret fund, afgørende kilde/test og den risiko det vedrører.
3. Foreslå den mindste patch inden for det allerede godkendte scope; læs
   indberettet evidens før statusændring. Testkode er ikke en testkvittering.
4. Udfør patch på en kopi, kør den relevante fejltest og en positiv kontrol.
5. Gem før/efter, faktiske resultater og næste mindste handling uden for target.

Stop tidligt ved opfyldt mål, manglende afgørende evidens, ikke-autoriseret
ændring, blokeret capability, uændret kandidat eller manglende fremdrift.
En ny iteration skal følge faktisk feedback, ikke blot give samme idé nye ord.
Frys den reviderede kandidat før evalueringen. En fejl opdaget i evalueringen
rettes først i næste aftalte runde; bevar den fejlede version og dens resultat.
Bevar fejlede forsøg. NOT_RUN tæller ikke som udført. Ved “op til” eller “indtil målet er nået” er
antallet et loft med tidligt stop. Ved et eksakt bestilt antal bevares antallet;
en uændret kandidat tæller kun med en konkret ny kontrol og begrundelse. Brug
én loop-ejer, når loopMOS/innoMOS/UBMA kombineres, og multiplicér ikke budgetter
ud fra metodernes navne. Reviewerrollen alene er ikke en ekstra runde.
En bruger kan bede om tre audits af tre forskellige grænser; rapportér dem
som audits, ikke nødvendigvis som tre nødvendige ændringer af target.

## Kildebevarelse: roller er ikke tilladelser

Brug eventuelt METHOD_CORE, HOST_ADAPTER, PRESENTATION og EVIDENCE som
beskrivende labels i rapporten. Klassificér efter indhold, ikke kun filendelse.
`agents/openai.yaml`, prompts og discovery-metadata kan påvirke adfærd. Et billede,
CV eller en reference kan bære nødvendig metode-/domæneinformation. Ingen af
etiketterne gør filen frit omskrivbar, offentlig eller uden for paritetskravet.

Rapportér separate byteændringer, forventet semantisk virkning og autorisation.
Et uændret SKILL.md er ikke bevis for uændret samlet metode, hvis en nødvendig
reference eller policy ændres. Metodeparitet er heller ikke alene et hashresultat.

## Målfejl og afgrænset conformance

Ved 'Plugin must include a skill, MCP server, or connected app': kontrollér
arkivrod, de reelle SKILL.md-filer, forventet sæt, schema og effektiv discovery.
Læs den rå fejl; den identificerer ikke automatisk den præcise årsag.

En ekstern brugerrapport er en case: tre Skills blev accepteret efter flere
samtidige ændringer. Uden de oprindelige pakker/logs er kausaliteten UNKNOWN.
Fjern ikke `policy.products` eller kræv compatibility i alle builds af den grund.
Ved isolerede tests ændres én dimension pr. sammenligning; øvrige bytes holdes fast.

Vedligeholderen kan bruge syntetiske 3-Skill-canaries ved release-test. Det er
ikke en ekstra plugin, hver slutbruger skal få oprettet. Nye kontoobjekter,
installation og betaling kræver separat dækkende mandat. Brug aldrig rigtige
CV'er eller private referencefiler som offentlige testdata.

LOCAL_INTEGRITY, TARGET_PREFLIGHT, CREATOR_ACCEPTANCE, READ_BACK og RUNTIME
skal have hver sit resultat og scope. En profil-PASS eller en tidligere accepteret
canary er ikke en Creator-accept af den aktuelle brugerpakke. Kontraktdrift gør
berørte profilclaims uafklarede; ret ikke datoen uden en faktisk genkontrol.

## Valgfri read-only checker

Læs [review_cycle.py](../scripts/review_cycle.py), før den køres. Python 3.10+
og standardbiblioteket er nok. Den anvender ingen targetkode, netværk eller writes.

```sh
python /sti/til/review_cycle.py cycle /run/cycle.json
python /sti/til/review_cycle.py receipt /run/receipt.json
```

Cycle-record har operation, max_cycles (1–3, standard 1), cycle, history,
candidate (relativ path + SHA-256), findings, planned_paths og authorized_paths.
History indeholder tidligere cycle-numre og candidate_sha256. Findings har id,
basis, subject_sha256 og evidence (relativ path + SHA-256). Valgfrie
release_guard.observed/current sammenlignes før en patch-record kvalificeres.
Brug kun faktisk givet brugerscope i authorized_paths; filen giver ikke samtykke.

Basis er executed_test, read_primary_source, observed_host_result, user_report
eller model_inference. De to sidste kræver afgørende evidens før patch. Et
LOCAL_PATCH_RECORD_ELIGIBLE-resultat betyder kun, at den indberettede lokale
record består checkene; caller skal stadig kontrollere sandhed, semantik og mandat.
Scriptet foretager ingen reparation eller ekstern handling.

Receipt-record binder candidate og contract (begge path + SHA-256), expected_skills
og observation: candidate_sha256, contract_sha256, skills, kind (SYNTHETIC eller
HOST_RESPONSE), observed_at, environment, outcome og evidence (path + SHA-256).
Et match hedder BINDING_MATCH_NOT_ATTESTATION; syntetiske svar hedder SYNTHETIC_ONLY.
Ingen signatur/autenticitet eller faktisk hostaccept verificeres af scriptet.

Exit 0 = den indberettede protokol gav en gyldig beslutning (også et korrekt STOP),
3 = review/evidens/scope mangler, 1 = ugyldig record/hashbinding. Disse exitkoder
er ikke package_skill.py's buildstatus. Checkerens records er selvrapporterede;
den er ingen sikkerhedsgrænse mod en caller, som fabrikerer historik eller rå logs.
Brug faktiske værktøjsresultater som ekstern evidens, og gem dem uden for target.

## Kilde og stop

[UBMA-proveniens](ubma-provenance.json) angiver læst canonical publication og
transportrepræsentation. De medtagne runtime-tekster er læsbare projektioner,
ikke nye kanoniske udgaver. Ingen løbende self-update eller obligatorisk
indlæsning af ubma/prismMOS i almindelige fagopgaver følger af denne pakke.
Stop efter den aftalte leverance og kontroller; åbne native tests er ikke
mandat til endnu en ubundet redesign-/hardeningrunde.

## Særligt ved read-back-hardening

Konkrete normaliserings- og completeness-fejl prøves mod [read-back](readback.md).
En delvist læst listing giver uafklaret fravær, ikke en manglende Skill. En
allerede læst ændring i root-metadata skal dog rapporteres, mens et ulæst overlay
forbliver uafklaret. Anvend den mindste lokale test; opret ikke nye canaries ved
hver brugeropgave, og lad ikke manglende eksterne tests blokere et aftalt lokalt run.
