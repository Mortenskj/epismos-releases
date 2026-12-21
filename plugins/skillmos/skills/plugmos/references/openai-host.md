# OpenAI-host — behovsstyret reference

Kildebaseline: rc2's læste OpenAI/Agent Plugin-dokumentation fra 2026-09-13. Revalidér mutable hostkrav, når de er load-bearing for den konkrete opgave.

## Skill/plugin
Den portable profil bruger `plugin.json` ved roden og `skills/<name>/SKILL.md`; MCP er ikke obligatorisk. `SKILL.md` bruger YAML `name` + `description`, og name matcher skill-folderen.

At en chat kan læse en skill-fil beviser ikke installation, automatic discovery eller hostaccept. Hold manuel runtimeindlæsning, installeret skill og discovery som forskellige evidenslag.

## MCP på OpenAI-host
Når et tool returnerer `structuredContent`, skal deklareret outputSchema og faktisk output være konsistente. Annotations/metadata beskriver adfærd; serveren håndhæver authorization og inputkontrol. Efter metadataændringer verificeres den faktisk annoncerede version efter reload.

## UI
Ved blank UI: skeln resource-read fra rendering. Kontrollér resource URI/MIME, template-binding og kun de CSP-origins, der faktisk kræves. Brug `frameDomains` kun ved reelle nested frames; wildcard/CSP-disable er ikke en standardreparation.

## Evidence boundary
Statisk formatkontrol er ikke hostaccept. En utilgængelig host/runtime gør den afhængige test `BLOCKED` eller `NOT_RUN`; det er ikke en grund til at opfinde en server eller et PASS.
