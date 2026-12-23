# Skills-only plugin: distribution og routing

## Aktuel dokumentationsbaseline — målt 2026-09-22

OpenAI ChatGPT Learn's "Build plugins" beskriver et plugin som en installerbar pakke, der kan indeholde skills, en MCP-server eller begge dele. Det manuelle minimum for en portable skills-only plugin er:

```text
plugin.json
skills/
  <skill-name>/
    SKILL.md
```

Skills under `skills/` opdages automatisk af den portable pakke. Der er ingen MCP-konfiguration i denne pakke.

Det betyder: pluginet er distributions-/installationslaget; den native ChatGPT/Codex Skill-runtime læser og anvender `SKILL.md`. Pluginet er ikke i sig selv en execution engine.

Kilde: https://learn.chatgpt.com/docs/build-plugins (læst 2026-09-22).

## Operatør-observation — semantic-route-probe

En bruger rapporterede en runtime-observation via:

```text
skills://plugins/semantic-route-probe/semantic-route-probe/skill.md
```

Observationen var, at ChatGPT kunne se skillen i registret, læse dens description og åbne den installerede `SKILL.md` med dens faktiske instruktioner.

**Evidensstatus:** Operator-rapporteret, ikke gentaget i denne pakkeopbygning. Den understøtter registry/distribution og content-read for den observerede installation.

## Hvad fundet ikke beviser

- Det beviser ikke på egen hånd, at den observerede plugin-manifest havde nul MCP-konfiguration.
- Det beviser ikke automatisk semantisk skill-valg fra en frisk, almindelig chat.
- Det beviser ikke, at en skill blev loaded eller fulgt for en bestemt opgave.
- Det beviser ikke hostaccept af denne plugMOS-pakke.

## Aktuel beslutning

For methodology-only MOS-skills er skills-only plugin den mindste arkitekturhypotese. Tilføj MCP først, når en konkret skill behøver nye eksterne data, handlinger eller system-writes. Behandl selection/routing som en separat acceptgate efter distribution er verificeret.
