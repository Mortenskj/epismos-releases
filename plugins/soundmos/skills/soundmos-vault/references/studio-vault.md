# soundMOS Studio Vault — optional Google Drive persistence

Studio Vault er et valgfrit, bruger-ejet persistence-lag. Det erstatter ikke ChatGPT-projektkontekst og er ikke en soundMOS-backend. Core soundMOS skal fungere uden Drive.

## Trigger og stop

Brug kun denne route ved konkrete intents som `gem`, `godkend og gem`, `lås den`, `bedste take`, `gem style`, `gem til favoritter`, `fortsæt <sang>`, `mine sange`, `stylehistorik`, `opret album/sang i Studio Vault` eller tilsvarende. Almindelig songwriting/brainstorming må ikke skrive til Drive.

Hvis Google Drive ikke er forbundet eller write ikke er tilladt, fortsæt musikarbejdet og sig kun ved en konkret persistence-opgave, at Studio Vault-write ikke kan udføres. Gentag ikke connection-påmindelser i almindelige musikopgaver.

## Canonical struktur

```text
soundMOS Studio/
├── 00_LIBRARY_INDEX              # Google Sheet; discovery/cache
├── Albums/
│   └── <Album>/
│       ├── ALBUM_STATE           # Google Doc; album authority
│       └── <Song>/
│           ├── SONG_MASTER       # Google Doc; saved creative authority
│           ├── STYLE_LOG         # Google Sheet; append-oriented history
│           └── Audio/            # only when user actually stores audio
├── Singles/
│   └── <Song>/
│       ├── SONG_MASTER
│       ├── STYLE_LOG
│       └── Audio/                # optional
└── Favorite Styles/
    └── FAVORITE_STYLES           # Google Sheet; snapshots
```

Track order ligger i `ALBUM_STATE`, aldrig i ustabile `01_`/`02_` folder-prefixes.

## Authority map

- `SONG_MASTER` = canonical **SAVED** creative state for one song.
- `ALBUM_STATE` = album identity, track order and album-wide locks/state.
- `STYLE_LOG` = historical style/take events; never authoritative current state.
- `FAVORITE_STYLES` = snapshot library; source-song edits do not mutate favorites.
- `00_LIBRARY_INDEX` = repairable discovery cache + links. If it conflicts with `SONG_MASTER`, `SONG_MASTER` controls and index may be repaired.
- Chat/session = working state, possibly newer **PENDING** state.
- Drive revision history = safety net, not a second current-state registry. For no-write verification, do not rely on `modifiedTime` alone: it may become visible later than the write. Prefer stable revision IDs/counts and content/readback evidence when determining whether a new write actually occurred.

## IDs og duplicate guard

Use stable `song_id`, `album_id`, `style_id` and `favorite_id` written into their authoritative artifacts. Human-readable folder names may change and are not identity. Before create:

1. Resolve the exact Studio Vault root (owner-selected or exact `soundMOS Studio`).
2. Check index and the intended parent folder for an existing matching ID/artifact.
3. If a prior partial create exists, repair/reuse it instead of making duplicates.
4. If title matches multiple songs and the choice changes the result, ask one short disambiguation.

Do not auto-delete orphaned/partial user files. Report partial state and repair idempotently.

## SONG_MASTER schema

Keep it human-readable. Recommended headings/fields:

```text
SOUNDmos SONG MASTER
song_id: ...
title: ...
relation: SINGLE | album_id / album title
status: ...
languages: ...
current_platform: ...
current_style_id: ...
best_take: ...
last_saved_at: ...

USER_DECIDED
...

LOCKED
...

OPEN
...

MASTER_DA
...

MASTER_EN
...

LOCAL TEST VERSIONS
...

INSTRUCTIONS
...

OPEN ISSUE / NEXT USEFUL STEP
...
```

Only include language/test sections that actually exist. Unknown remains unknown. A save updates only the fields/sections authorized by the user's current decision; do not silently rewrite unrelated masters or locks.

## STYLE_LOG schema

Use a Sheet with an append-oriented history. A robust v1 header is:

`event_id | style_id | timestamp | event_type | platform | language_version | style_text | settings_exclude | take_reference | qa_result | decision | supersedes_or_reference`

Typical `event_type`: `STYLE_SAVED`, `STYLE_TESTED`, `STYLE_PROMOTED`, `TAKE_MARKED_BEST`, `NOTE`.

When a style is later promoted, append a promotion event for that `style_id`; do not turn STYLE_LOG into current authority. `SONG_MASTER.current_style_id` is the current pointer. Exact style text should exist in at least the style's save/test snapshot row so the style can be reconstructed.

## FAVORITE_STYLES schema

Use a Sheet with snapshots:

`favorite_id | name | style_text | platform | tags | source_song_id | source_style_id | note | created_at`

“Gem til favoritter” copies the exact style text and relevant metadata at that moment. Later song/style edits do not change the favorite automatically.

## 00_LIBRARY_INDEX schema

Use a compact Sheet:

`song_id | title | type | album_id | album_title | status_cache | folder_url | song_master_url | style_log_url | last_saved_at`

Never store full lyrics/styles here. It is lookup/cache only.

## ALBUM_STATE schema

Keep it human-readable and local to the album:

- `album_id`, title, status, last_saved_at
- album-wide USER_DECIDED / LOCKED / OPEN
- ordered track list using stable `song_id` + human title
- album-wide creative DNA only when actually user-decided/locked for that album

No album DNA leaks to singles/other albums.

## Explicit save protocol

Default v1 = explicit milestone save. A clear save decision can authorize the relevant write, including `gem`, `godkend og gem`, `gør den til master`, `lås den`, `den bruger vi` when context clearly means save, `bedste take`, `gem style`, `gem til favoritter`.

For each save unit:

1. Resolve target artifact + stable IDs from current Drive state.
2. Read current state before mutation when overwriting/updating an existing Doc/Sheet.
3. Apply the smallest write.
4. Read back the changed field/section/row or metadata.
5. Only then report `gemt`.

If a multi-artifact operation partially succeeds, report `PARTIAL_SAVE` with what is confirmed and what remains. Never claim atomicity across separate Drive files.

## OAuth Drive create/move pattern

Do not assume native Docs/Sheets can be created directly in a chosen folder. On connections where parent-on-create is unsupported:

`create native file → get metadata/current parents → update_file(addParents=destination, removeParents=verified old parent) → verify metadata/listing`

Folders can be created under an explicit parent when the connected action supports it. Never invent a parent id.

## Resume workflow

For `fortsæt <sang>`:

1. Find exact Studio Vault root; use targeted search only when its id is not already known in the current context.
2. Use `00_LIBRARY_INDEX` to resolve candidate `song_id` and links.
3. Read `SONG_MASTER` as saved authority.
4. Read `STYLE_LOG` only when style/take history matters for the current request.
5. Read `ALBUM_STATE` only when album scope matters.
6. Compare with any newer PENDING state in the current conversation; do not silently replace it with older SAVED state.
7. Continue from the resolved state.

If index is stale but the Song Master is found, repair index only during an authorized persistence action, not during pure read-only music work unless the user asks.

## Audio

Create `Audio/` only when the user actually asks to store audio or a real file reference is available to the Drive connector. Do not scrape/download audio from a public link merely because it is mentioned. Audio analysis remains subject to soundMOS audio-evidence rules.

## Privacy and scope

Write only inside the owner-selected or soundMOS-created Studio Vault. Initial discovery may search specifically for the exact vault name; do not use broad Drive content searches to build a profile. Never package user Drive content into a soundMOS release. Connector permissions govern access; soundMOS makes no stronger privacy promise.

## Failure/recovery states

Use precise states when material:

- `VAULT_NOT_CONNECTED` — persistence unavailable; core soundMOS unaffected.
- `TARGET_AMBIGUOUS` — multiple candidate vaults/songs would change the write/read target.
- `PARTIAL_CREATE` — some folders/files created; reuse/repair on retry.
- `PARTIAL_SAVE` — some writes read back, others failed/not run.
- `READBACK_FAILED` — do not say saved.
- `INDEX_STALE` — canonical master conflicts with cache; master controls.

Stop once the requested persistence action is confirmed. Do not perform housekeeping beyond what is needed for that request.
