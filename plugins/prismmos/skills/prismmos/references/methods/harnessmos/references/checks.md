# Kontrolprofil 0.1.0

Profil: HARNESS_SNAPSHOT_SUBSET_2026_10_02. Dateret 2. oktober 2026.
Dette er lokale kontrolregler og udvalgte formatkrav, ikke fuld platformaccept.

## Faktisk dækkede mekaniske checks

Checkeren læser en mappe, en ZIP uden udpakning eller en enkelt fil. Den bruger
PyYAML til sikker YAML-parsing med afvisning af duplicate keys og markdown-it-py
CommonMark til aktive links, billeder og reference-links. Kodeeksempler tælles
ikke som aktive links. Parse af destinationsstier bevarer NBSP og andre tegn;
URL-normalisering må ikke skjule en lokal sti. Referencer til filer og mapper
kontrolleres kun inden for snapshot. Query/fragment fjernes fra filstien;
selve fragmentet kontrolleres ikke. Eksterne URLs tilgås ikke.

SKILL.md: frontmatter, navn, directory-match, description og udvalgte valgfrie
felter. Unicode-navne accepteres efter den navngivne profil. Tom instruktionsdel
er en ekstra lokal harnessMOS-regel, ikke et påstået universelt platformkrav.
Flere skills med samme navn giver review af mulig discovery-konflikt, ikke en
universel erklæring om ugyldighed. Krav til forventet skill-sæt og nødvendige
filer anvendes kun ved eksplicit `--expect` og `--required`.

plugin.json: entydig JSON, versioneret identitet og et lille udsnit af portable
OpenAI-extension-/assetreferencer. Ingen fuld schema-, ikon-, policy-, hook-,
MCP-, host- eller Directoryvalidering. Brug skillMOS til den egentlige pakning.
Legacy overlays kræver særskilt effektiv-konfigurationsreview.

## Kørsel

```sh
python /FAKTISK/STI/check_harness.py /FAKTISK/INPUT.zip
python /FAKTISK/STI/check_harness.py /FAKTISK/INPUT.zip --expect min-skill
python /FAKTISK/STI/check_harness.py /FAKTISK/UDDRAG --partial
python /FAKTISK/STI/selftest.py
```

Stierne er pladsholdere, ikke eksisterende filer. JSON går på stdout. Redirect
kun til en ny fil uden for inputmappen. Scriptet hverken installerer dependencies,
kontakter netværk, importerer targetkode eller retter inputtet.

## Resultatmodellen

`execution` er COMPLETED, PARTIAL eller BLOCKED. Fravær af en faktisk kørsel
rapporteres af skillen som NOT_RUN, aldrig som en simuleret scriptkvittering.
`issues[].kind` er FINDING (påvist i det navngivne check), REVIEW (afgrænsning eller
uafklaret forhold) eller ERROR (kontrolproblem).

`decision` er PASS_SCOPED, FINDINGS, INCOMPLETE, EMPTY eller BLOCKED.
INCOMPLETE har forrang, men de allerede påviste fund bevares i resultatet.
Exitkoder: 0 PASS_SCOPED; 1 FINDINGS; 2 INCOMPLETE/BLOCKED; 3 EMPTY.

Rapporten medtager læste filers byteantal/hashes, snapshot-hash, parser-/Python-
versioner ved CLI-kørsel og kontrolomfang. Snapshot-hash identificerer de bytes,
der faktisk blev læst; den er ikke bevis for oprindelse eller uændret live-repo.
`source_complete` er inputantagelsen, ikke et bevis for kontrol uden læsefejl.

## Grænser

Maks. 1000 poster, 2 MiB pr. fil, 32 MiB samlet og 48 niveauer. Overskridelser er
budgetafgrænsninger, ikke bevis for ondsindet materiale. ZIP-identitetskollision,
traversal, kryptering og symlinks blokerer snapshot. Ved almindelig mappe fortsætter
uafhængige checks efter lokale læseproblemer, men samlet resultat bliver ufuldstændigt.
Ingen garanti mod en ondsindet samtidig skriver i samme filsystem.

YAML-aliaser/ankre er REVIEW i piloten. Denne YAML-parser kræver string keys i
mappings, også nested; ukendte komplekse extensions kan derfor kræve anden parser/
profil. HTML kræver separat review. Filanchors, prose-/scriptdependencies,
symlinkmål, eksterne filer og faktisk agentadfærd er ikke valideret. Filer nævnt
kun i kode/prosa kan stadig være nødvendige; læs dem i det semantiske lag uden at
omfortolke alle eksempler til krav. Der er ingen all-clear om hele produktet.

## Kildegrundlag

- Agent Skills specification: https://agentskills.io/specification
- OpenAI Build skills: https://developers.openai.com/plugins/build/skills
- OpenAI Package your plugin: https://developers.openai.com/plugins/build/plugins
- CommonMark link destinations: https://spec.commonmark.org/0.31.2/#link-destination

Kilderne er formatgrundlag. Det lokale script og dets tests definerer det
begrænsede implementerede udsnit. Rýni inspirerede problemvalget; ingen af deres
kildekode eller assets er kopieret ind. Ingen head-to-head-overlegenhed er målt.
