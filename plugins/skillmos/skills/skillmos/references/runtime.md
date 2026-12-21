# Format, distribution og indlæsning

## Fælles formatpolitik

Nye skillMOS-builds er **portable-first**: root `plugin.json` med den aktuelle
Agent Plugins-schema er kanonisk for plugin-identitet, og portable Skills
discoveres fra root `skills/`. OpenAI-specifik præsentation ligger under
`extensions.com.openai`. `.codex-plugin/plugin.json` kan bevares som et
compatibility overlay, når ældre klienter eller en eksisterende release gør det
relevant [S1].

Eksisterende målplugins bevarer som udgangspunkt deres fungerende understøttede
format. Migration er en særskilt, autoriseret ændring — ikke en bivirkning af
konvertering. Denne skillMOS-bundle bruger selv root `plugin.json` samt et
synkroniseret compatibility overlay som første migrationsfixture.

Når `extensions.com.openai` er et objekt, erstatter det hele
`.codex-plugin/plugin.json` som kilde til OpenAI-specifikke indstillinger; der
foretages ingen merge. Bevarede værdier i overlayet hjælper derfor ikke, hvis de
mangler i inline-objektet. Legacy `skills`/`mcpServers` kan ikke ændre portable
komponentdiscovery [S1]. Sammenlign effektiv konfiguration før og efter en
migration, ikke blot filtilstedeværelse.

Lokal byggepolitik: vores releases versionsmærkes, og konverteringen skal
indeholde alle aftalte Skills. Det er ikke en universel regel om, at alle
plugins har Skills, obligatorisk version eller præcis ét manifest.
Bevar apps, hooks og dependencies i en eksisterende pakke; kontrollér deres
konkrete kontrakter. Ukendte felter kræver gennemgang frem for blind sletning.

## Veje ind i værten

Dokumentationssnapshot, genlæst 28.09.2026: Learn beskriver standalone Skills til
desktop/Codex og pluginbundne Skills til Chat/Work på web, desktop og mobil [S3].
Help beskriver workspace-managed Skills på berettigede konti under lokale
adgangsregler [S6]. Brug den importvej, som faktisk findes på modtagerens konto.
Disse kilder er ikke en installationskvittering for denne kandidat.

Ved aktivering: navn/description bruges før fuld metodetekst. Skriv derfor
kerneopgaven tidligt i description. Eksplicit valg og implicit opgavematch er
begge dokumenteret [S3]. En tilladelse til implicit invocation er ikke et
løfte om aktivering i enhver chat. Test målfladen i nye samtaler.

Ved en konkret fejl undersøges i rækkefølge: distribution/adgang → discovery
→ faktisk læsning → værktøjer → metodens resultat. En adgangsafvisning siger
kun noget om den forsøgte vej. En manglende UI-chip afgør ikke installation.
Brug faktisk eksponerede ressourcer; ingen gættede URI'er eller prioritetsfelter.
Regler i en aldrig læst Skill kan ikke styre den første besked.

Hvis Creator melder “Plugin must include a skill, MCP server, or connected app”,
mens Skill-filer findes, undersøg discovery: arkivrod, supported manifest,
direkte `skills/<navn>/SKILL.md`, effektiv OpenAI-konfiguration og konkret
compatibility-behov. Fysisk tilstedeværelse er ikke host-discovery. Tilføj ikke
rutinemæssigt begge manifests, og fjern ikke policy.products uden isoleret evidens.

Brug [målpreflight](target-preflight.md) til kendte metadataafvigelser. Det er
et dateret lokalt udsnit; det attesterer ikke Creator-import. Strengere
Directory-krav er ikke default for private builds.

## Metadata og grafik

I det læste submission-snapshot må `policy` indeholde `products` og
`allow_implicit_invocation`. Hvis products er med, er værdierne CHAT/CODEX;
implicit-feltet er boolean. Products er ikke obligatorisk [S5].
`agents/openai.yaml` er valgfri i den generelle Skill-struktur [S3].
Bevar relevante metadata og efterprøv konkrete ændringer mod aktuel kilde.

SVG er et dokumenteret ikonformat; et PNG-eksempel er ikke et generelt krav.
S5's afsnit "Image errors" beskriver **Directory-branding**: kvadratiske ikoner,
minimum 48 × 48 og numeriske SVG-dimensioner uden enheder/procenter. Det er
ikke en generel tilladelse til at ændre en mål-Skills ikon eller et blanketkrav
om 512 × 512. Helperen rapporterer sin deklarerede ikonprofil separat fra den
sikre, komplette og kildebevarende pakning. En profil med FAIL gør samlet status
REVIEW, men blokerer ikke alene en byte-bevarende lokal kandidat [S5].

Bevar ikonbytes ved ren konvertering. Forklar et kendt målkrav og den nødvendige
beslutning før eventuel autoriseret ændring. Privat import og fuld Directory-
accept er ikke testet af helperen. PASS i ikonprofilen er kun PASS for dens
kontroller, ikke for en komplet tilmelding.

Parseren klassificerer numeriske værdier, px og relative enheder uden rå
konverteringsfejl. Procenter giver ingen kendt absolut størrelse. viewBox bruges
kun som dimensionsgrundlag, når width og height faktisk mangler; det skjuler
ikke eksplicitte enheder eller procenter. Negativ/ikke-finit geometri, ugyldigt
XML og entities afvises. Uafklaret aktivt SVG-indhold eller eksterne referencer
blokerer build til særskilt gennemgang; kontrollen er ikke fuld SVG-sanitization.

## Privat oprettelse og opdatering

Når opgaven omfatter faktisk konto-state, læs
[Plugin Creator lifecycle](plugin-lifecycle.md) og discover den aktuelle
Creator-kontrakt. Creator er et adapterlag; lokal tekst-/kildevedligeholdelse og
pakning må fortsat kunne udføres uden Creator.

Ved CREATE: deduplikér hvor discovery tillader det, byg/validér først og lad
backend-konteksten vælge den relevante konto/workspace-placering. Spørg ikke
rutinemæssigt brugeren om scope. Ved UPDATE: resolve eksakt backend plugin-id,
læs current release, bevar scope/audience, og brug dens `current_release_id` som
guard for en senere write. Ændrer release sig, genlæs og reconciliér; indsæt ikke
blot et nyt release-id i en kandidat bygget mod gammel state.

Efter en autoriseret create/update skal den resulterende release læses tilbage
og sammenlignes med hele kandidaten efter [read-back-proceduren](readback.md).
Ophav, prompts og eventuelle tilføjede personoplysninger må ikke skjules under
normalisering. Rapportér `PACKAGE_VALIDATED`,
`ACCOUNT_WRITE_SUCCEEDED` og `READ_BACK_VERIFIED` separat. Udeladte filer ved
Creator-update bevares; omission er derfor ikke deletion. Historiske releases
hentes kun ved konkret regressions-/historikbehov.

Undgå konkurrerende standalone- og pluginkopier. Oprettelse, installation,
indlæsning, anvendelse og ny-chat-test er separate evidenslag [S4]. Et script
eller en projektinstruktion er ikke en scheduler.

## Primærkilder

- [S1] Package your plugin: https://developers.openai.com/plugins/build/plugins
- [S2] Build plugins: https://learn.chatgpt.com/docs/build-plugins
- [S3] Build skills: https://learn.chatgpt.com/docs/build-skills
- [S4] Plugins: https://learn.chatgpt.com/docs/plugins
- [S5] Submission errors: https://developers.openai.com/plugins/deploy/submission-errors
- [S6] Skills in ChatGPT: https://help.openai.com/en/articles/20001066-skills-in-chatgpt
- [S7] Build skills: https://developers.openai.com/plugins/build/skills

Ved senere formatændringer genlæses relevante primærkilder. Ovenstående er
daterede parafraser; kontrolproceduren og defaults er skillMOS' egen standard.
