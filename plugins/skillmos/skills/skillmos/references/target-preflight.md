# Målpreflight — afgrænset metadata, ikke backendaccept

Vælg fra den faktiske målvej, uden en ekstra brugermenu. Ved OpenAI-pluginimport
brug --target-profile openai-package. En anden host eller ukendt importvej får
NOT_RUN og en konkret restopgave. Kør kontrollen på den færdige ZIP.

Profil: OPENAI_PACKAGE_METADATA_2026_10_02. Dateret 2. oktober 2026.
Grundlag: [OpenAI submission errors](https://developers.openai.com/plugins/deploy/submission-errors).
Den læste side skelner fælles pakkechecks fra strengere Directory-submission.

Denne helper kontrollerer et udsnit: effektivt interface, obligatoriske tekstfelter,
version, forfatter, kategori, URL-format, antal/længder og enkeltlinjetekst.
Plugin-prompts bevarer deres string/array-type og rækkefølge. Den kontrollerer
ikke fuldt schema, hostnormalisering, scans, komplet Unicode-understøttelse,
brandingkontrast, Directory-accept eller runtimevalg. Dens tekstfilter er konservativt;
en afvigelse er anledning til konkret kompatibilitetsreview, ikke tavs kildeændring.
Forny profilen ved en relevant dokumentationsændring frem for at kalde datoen aktuel.

Målpreflight FAIL/REVIEW ændrer ikke kildefiler. Lever om nødvendigt den sikre
kandidat med præcis restopgave; kald den ikke Creator-kompatibel. En profil-PASS
viser kun, at de navngivne checks bestod. Creator-accept er separat NOT_RUN,
indtil den konkrete backend accepterer arkivet. Read-back og native brug er
yderligere lag. Almindelige private builds får ikke Directorys kortere listing-
og starterpromptgrænser eller attestations-/reviewkrav som ekstra byggekrav.

Rapportér uden ekstra bureaukrati:

| Kontrol | Resultat |
|---|---|
| Pakkens indhold | PASS / FAIL / REVIEW / BLOCKED |
| Kildebevarelse | PASS / FAIL / NOT_RUN, med eventuelle autoriserede diffs |
| Målpreflight | PASS / FAIL / REVIEW / NOT_RUN + profil og dato |
| Creator-accept | PASS / FAIL / NOT_RUN |
| Read-back | PASS / FAIL / NOT_RUN |

Conversion kræver originalbytes for målt kildebevarelse. Uden dem: NOT_RUN,
samlet REVIEW og en kandidat hvis øvrige pakkekrav består. CREATE kan bygges
uden originaler; NOT_RUN er da ikke et manglende conversion-bevis. Et mismatch
med leverede originaler er FAIL og blokerer build, medmindre en præcis allerede
autoriseret before/after-diff matcher. Fravær af Creator blokerer ikke lokal build.
