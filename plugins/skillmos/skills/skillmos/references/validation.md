# Kontrol og evidens

## Lokalt acceptgrundlag

Kontrollér arkivet, som afleveres. Brug [helperen](../scripts/package_skill.py)
til sikre stier, CRC, YAML/JSON, aktive Markdown-referencer, deklarerede ikoner,
forventet Skill-sæt og filparitet. Læs også metodens faktiske referencekobling
og dependencies: et korrekt link er ikke dokumentation for, at modellen følger det.

Helperens profil er LOCAL_SKILLS_ONLY_PLUGIN_SUBSET. Det er ikke hele OpenAI's
import-/directory-schema. For portable pakker med både root `plugin.json` og et
compatibility overlay kontrollerer skillMOS desuden, at gentagne identity-,
version-, description-, author- og interfaceværdier er synkroniserede. Dette er
en lokal preservation-gate, ikke en garanti for hostadfærd. `defaultPrompt` må
være en string eller højst tre strings; dens type, rækkefølge og fulde værdi er
en invariant ved migration. Skillens `agents/openai.yaml` `default_prompt` er et
separat felt og må ikke conflates med pluginens starter prompts.

Version kræves af vores releasebuild, ikke af alle
portable målpakker. Ukendte felter bevares; ukontrolleret gyldighed giver REVIEW.
Apps, hooks og MCP-konfiguration kræver kontrakt-/hostgennemgang. En legitim
app-only plugin falder uden for denne konverteringsprofil, ikke nødvendigvis
uden for platformens muligheder.

Når det effektive OpenAI-manifest deklarerer `onboardingSkill`, skal stien
pege på en eksisterende `./skills/<navn>/SKILL.md` i denne pakkes rod. Kontrollen
bruger inline-indstillingerne, når de findes, og ellers compatibility-
manifestet. Den verificerer den pakkede henvisning. Setupkørsel i værten
kræver sin egen test.

CommonMark via markdown-it-py adskiller aktive inline-/reference-links og
billeder fra inline-, indrykket og fenced kode. HTML, anchors inde i filer,
prose-/scriptdependencies og eksterne URL'ers indhold valideres ikke af
linkkontrollen. HTML giver REVIEW. Udefinerede reference-labels er almindelig
tekst efter parserens regler og skal gennemgås manuelt ved tvivl.

Lokale sikkerhedsgrænser: højst 1.000 poster, 16 MiB pr. fil og 64 MiB samlet.
Ingen traversal, case/Unicode-kollisioner, interne symlinks eller overskrivning.
Legitime symlinkede forældremapper tillades efter kanonisering; selve outputtet
må heller ikke være en dangling symlink. Cachefiler som .git/__pycache__ er
ikke del af snapshot. Dette er lokale regler og ikke en sandbox mod en
samtidig ondsindet proces, der kan ændre mapper, mens værktøjet kører.

Mindste regressionskontrol: en komplet pakke skal bestå; kopier uden SKILL.md,
med tom instruktionsdel, manglende reference og et manglende bundlemedlem skal
fejle. Supplér efter ændringen, fx inline-kode, stialiaser, manifests og metadata.
Test også `build .` fulgt af inspect samt et lille ikon kombineret med en manglende reference: kun det første komplette tilfælde må skrive output.
Bevar låste elementer og AUDIT's læsende adfærd. Brug små disposable fixtures.

## Supplerende målprofil og kildeparitet

Læs [målpreflight](target-preflight.md). Helperen rapporterer samlet
source_parity_status: FAIL ved målt mismatch, NOT_RUN når originaler mangler,
PASS når alle forventede/faktiske Skills har kontrollerede originaler og kun
autoriserede diffs. Per-Skill-resultater og autoriserede ændringer bevares.
PASS med autoriserede diffs betyder bevaring af den aftalte metodekontrakt,
ikke at alle bytes er identiske. Ved conversion giver NOT_RUN samlet REVIEW;
CREATE kræver ikke originaler.

Target-preflight er en navngiven, dateret delkontrol med egne resultater.
Metadata-FAIL giver samlet REVIEW, uden at ændre packaging_status. Creator-
accept og read-back er NOT_RUN indtil de faktisk er udført. En kandidat med
målpreflight-FAIL må leveres med præcis restopgave, ikke erklæres importklar.

`flow_check` læser bundlet som helhed: henvisninger med @ foran et Skill-navn, der ikke peger på
en Skill i pakken, og stavevarianter af samme godkendelsesord (samme ord med
mellemrum, bindestreg eller dobbelt understregning i stedet for `_`). REVIEW giver samlet REVIEW, men blokerer ikke build. Den
forstår ikke prosa ("trin 7" om det forkerte trin) eller hvem der udsender et
token; det står i `not_checked`. `privacy_scan` er en oplysning før upload:
vedlagte dokumenter, e-mails, Google Drive-links og CPR-lignende tal. Den
ændrer aldrig status og er ingen PII-detektor. Read-back bruger
[en separat sammenligning](readback.md). Den eksisterende builders normalizations
er ikke en attest for bevaret ophav eller andre metadata efter et kontowrite.

Gem genkørbare testkilder, syntetiske fixtures, dependency-versioner, inputhashes
og logs uden for target. En historisk PASS-log uden testkilder er ikke en genkørsel.

## Rapportér lagene hver for sig

| Lag | Relevant observation |
| --- | --- |
| Pakket | Slutbytes, CRC, forventet indhold, referencekobling og kilde/diff. |
| Package validated | Lokal kandidat bestod de navngivne checks. |
| Account write | Faktisk create/update-svar for den konkrete release. |
| Read-back | Den skrevne release blev genlæst og sammenlignet med kandidaten. |
| Oprettet | Faktisk værktøjssvar og genlæst pluginpost. |
| Installeret | Identificeret version på den konkrete konto og overflade. |
| Eksponeret/indlæst | Sessionens Skill-ressource og observeret læsning før/under svaret. |
| Anvendt | Faktisk output og handlinger vurderet mod metodens invariants. |
| Automatisk valgt | Naturlig opgave uden navn/@/bootstrap og observeret selection/load. |

PASS/FAIL/NOT_RUN/BLOCKED vedrører en navngiven test. REVIEW kan betyde uafklaret lokal kontrol eller afvigelser i den separate
Directory-ikonprofil. `packaging_status` viser, om lokal pakning er godkendt;
`target_compatibility` viser kun den navngivne ikonprofils resultat.
Målpreflight og kildeparitetsstatus er separate felter; deres REVIEW kan stadig
give artifact_created: true, når pakkens lokale sikkerhed og indhold består.
`artifact_created` viser, om build faktisk skrev en fil. Et lokalt korrekt
arkiv kan bevare et ikon med målprofil-FAIL og samlet REVIEW. Uafklaret lokal
sikkerhed, metadata eller indhold giver ingen buildfil. Manglende loadproveniens giver UNVERIFIED, ikke sikkert fravær.
Hash, UI-chip, kendt markør eller genkendeligt svar beviser ikke tidligere
indlæsning. En læsning bagefter dokumenterer kun adgang på det senere tidspunkt.
Kildebaseret anvendelse angives som IN_CONTEXT_SOURCE_BASED.


## Creator lifecycle-kontroller

En update-kandidat bindes til den `current_release_id`, som blev læst fra den
aktuelle plugin-state. Ændrer release sig før write, er kandidaten stale og skal
reconcileres mod frisk source; release-id må ikke blot udskiftes. Creator-update
overlay'er uploadede filer og bevarer udeladte filer, så omission dokumenterer
ikke deletion.

Ved migration til portable root-manifest sammenlignes **effektiv konfiguration**:
root-identitet, komplet OpenAI-interface, starter prompts, assets, URLs,
capabilities/category og Skill-sæt. Manifestbytes forventes at ændre sig; en
semantisk repræsentationsændring må derfor dokumenteres som sådan frem for at
kaldes byte-paritet.

## Lille adfærdsscreening

Fastlæg facit før kørsel: komplet Skill med støttefiler; manglende nødvendig
reference; to Skills i ét bundle; AUDIT uden ændringer. Kør samme input i nye
isolerede sessions med normal værtsadgang og med eksplicit læst kandidat.
Bevar de creators og værktøjer, baseline faktisk har. Sammenlign slutpakker,
metodeparitet, mangler og nødvendige brugerrettelser. Inkludér forrige version
ved påstand om forbedring over den. En lille screening er ikke generel overlegenhed.

## Native hosttest

Afprøv eksplicit brug, naturlig opgave, irrelevant opgave og manglende input i
ægte nye chats. Native ambient må ikke få vedhæftet metoden eller en
bootstrapinstruktion. PROJECT_ASSISTED testes separat med projektopsætningen.
Notér dato, konto/plan når kendt, klient, Chat/Work-mode, version/hash, prompt,
faktiske outputs, loadproveniens og alle fejl. Slutoutput vurderes særskilt fra load.

Uden reelle nye sessions eller nødvendig adgang: lever fixtures/testprotokol og
NOT_RUN/BLOCKED. In-context cases eller en Python-router er ikke en ny chat.
Historiske praksiscases beholder deres faktiske version og scope. De overskriver
ikke andre versioners NOT_RUN. Manglende merværdi over baseline skal rapporteres.
Afslut efter relevante kontroller; åbne hosttests er ikke mandat til flere ændringer.

## Bounded cycles og receiptbinding

[Hardening](hardening.md) beskriver betinget UBMA, early stop og et lille
valgfrit record-check. Det er en anden kontrol end pakkevalideringen: et
STOP_READ_ONLY kan være en korrekt protokolbeslutning, ikke en build-PASS.
Et hashbundet råsvar er ikke automatisk ægte; scriptet attesterer hverken
Creator-accept, årsagssammenhæng eller runtime. Genbrug ikke en canary-receipt
for andre arkivbytes, forventede Skills, kontrakter eller miljøer.

Test ved ændring: én lokal scoped plan, AUDIT med patchforsøg, CONVERT med
ikke-autoriseret adapterændring, uændret kandidat, overtrukket loopbudget,
stale release, ændret evidensfil samt receipt fra forkert pakke eller skill-sæt.
Både positive og negative kontroller skal bruge faktiske testkørsler.
De tre syntetiske Skills og lokale kontrolresultater er ikke den eksterne brugers originale
materiale og lukker ikke den præcise hostfailure uden rå before/after-evidens.

## Inputvalidering og read-back er forskellige tests

Den stramme egenpakke-validering bevares. Kør den på det arkiv, vi skal aflevere.
Kør dernæst readback.md's comparator på det forventede komplette output og de
faktiske genlæste data. Godkend ikke et uventet author/email/defaultPrompt blot
fordi JSON og Skill-paritet er gyldig. Lokal comparator-PASS beskriver kun de
sammenlignede bytes/felter; det er ikke en ny Creator- eller runtimeobservation.
