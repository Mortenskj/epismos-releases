# Plugin Creator lifecycle

Dette lag binder skillMOS' kilde- og pakkekontrol til den konto-lifecycle, som
den aktuelt eksponerede Plugin Creator faktisk understøtter. Creator er et adapterlag:
source discovery, metodebevarelse, expected Skill set, diff og lokal validering
forbliver skillMOS' ansvar. Kontooperationer udføres kun, når brugerens opgave og
den eksponerede værktøjskontrakt giver mandat.

## Vælg vej ud fra faktisk state

### Ny plugin

1. Identificér mål og forventet plugin-identitet.
2. Søg efter en eksisterende matchende plugin, når discovery er tilgængelig.
   Fravær i en ufuldstændig listing er ikke bevis for, at pluginen ikke findes.
3. Byg og validér kandidaten lokalt først. Nye builds er portable-first med root
   `plugin.json`; en `.codex-plugin/plugin.json` kan bevares som compatibility overlay.
4. Kald først `create_plugin`, når creation faktisk er autoriseret. Backend-konteksten
   afgør den relevante konto/workspace-placering; spørg ikke rutinemæssigt brugeren
   om scope.
5. Efter succes: læs den oprettede release tilbage med `get_plugin_files` og
   kontrollér identitet, version, Skill-sæt, ændrede tekstkilder og assetreferencer.

### Eksisterende plugin

1. Resolve det eksakte backend `plugin_id`; et displaynavn, slug eller GPT-id er
   ikke en erstatning.
2. Brug `get_plugin_files` uden read_paths som første read. Paginér fillisten
   og læs derefter eksakte returnerede stier. Gem `current_release_id`.
3. Brug `get_owned_plugin_archive` kun når binære/store filer eller et komplet
   arkiv faktisk er nødvendigt.
4. Byg den mindst mulige autoriserede ændring mod den læste current release.
5. En fremtidig write skal bruge den observerede `current_release_id` som
   `expected_release_id`. Hvis current release har ændret sig, STOP: læs frisk
   state og afstem kandidaten igen. Erstat aldrig blot release-id'et på en gammel
   kandidat.
6. Efter succes: læs release tilbage og verificér den faktiske resulterende state.

## Konsistent snapshot og read-back

Paginér get_plugin_files, indtil next_offset er null. Læs nødvendige tekstfiler
i batches inden for værktøjets aktuelle read_paths-grænse (observeret 20).
Kræv samme plugin-id og current_release_id i alle batches; behold ikke et
blandet snapshot. Ændres release: stop, læs fra begyndelsen og reconciliér.
Ved read-back kontrolleres samme konsistens før sammenligning. Hent binær-
arkiv kun ved behov; match archive-release til snapshot. Rapportér manglende
byteadgang som UNVERIFIED og gentag ikke write for at opnå en kvittering.

Brug [read-back-proceduren](readback.md) til en særskilt intended/observed-
sammenligning. En historisk bekendt værdi er ikke en generel metadata-undtagelse.
Forfatterændringer og nye emailfelter rapporteres, selv når Skill-kilderne er
bevaret. Den snævre capabilities-forskel i et ignoreret fallback registreres
separat; øvrige forskelle skal forklares og må ikke automatisk godkendes.

## Update-overlay er ikke deletion

Creator-opdateringer overlay'er uploadede filer. Udeladte filer bevares. Derfor:

- ADD: understøttet, når kandidaten ellers er gyldig.
- CHANGE: understøttet med eksplicit diff og korrekt release-guard.
- DELETE: må ikke erklæres udført alene ved at udelade filen fra update-arkivet.

En aktuelt eksponeret kontrakt kan have eksplicit `delete_paths`. Kontrollér
den faktiske write-funktion, før support antages. Fravær fra et arkiv er aldrig
i sig selv et delete-kald. En bestilt deletion kræver konkrete, autoriserede
stier og efterfølgende read-back. Uden understøttet action stoppes den del.
Læsning af et schema eller en foreslået diff skaber ingen sletteautorisation.

## Historik er diagnostik, ikke standardarbejde

Brug `list_plugin_releases` og `get_owned_plugin_archive(release_id)` kun når
brugeren beder om en tidligere version, eller når regression/HARDEN/ROUTING
konkret kræver en historisk sammenligning. Den aktuelle release er baseline for
rutineændringer.

## Portable migration

Nye plugins bruger som udgangspunkt Agent Plugins 1.0 root `plugin.json`.
Eksisterende fungerende plugins migreres kun med eksplicit grundlag. Ved migration
fra compatibility-only:

- start fra den faktiske eksisterende konfiguration, ikke en starter-template;
- bevar root-identitet og hele den effektive OpenAI-interface;
- husk at `extensions.com.openai` erstatter compatibility-overlayet som kilde til
  OpenAI-specifikke indstillinger, når objektet findes; der er ingen merge;
- synkronisér gentagne identity/version/description/author/interface-felter, hvis
  overlayet bevares;
- sammenlign effektiv konfiguration før og efter migration, ikke kun filtilstedeværelse.

## Evidensstatus efter kontooperation

Rapportér mindst disse lag separat:

- `PACKAGE_VALIDATED`: den konkrete kandidat bestod de navngivne lokale checks.
- `ACCOUNT_WRITE_SUCCEEDED`: Creator returnerede succes for den konkrete write.
- `READ_BACK_VERIFIED`: den skrevne release blev genlæst og sammenlignet med
  den autoriserede kandidat.

En write-success er ikke automatisk read-back verification. En read-back kan
heller ikke bevise ambient selection i en ny chat.

## Afgræns en conformance-observation

En Creator-accept gælder det faktisk indsendte arkiv på den observerede vej.
Bind testens rå svar til arkivhash, forventede Skills, profil/kontrakt, tidspunkt
og miljø. En accepteret maintainer-fixture er ikke en attest for andre outputs.
Et syntetisk svar eller et hashmatch er ikke en rigtig Creator-kvittering.
Et uklart eller vellykket create-svar må ikke automatisk retries for at skaffe
bevis. Indhent faktisk state eller rapportér grænsen.
