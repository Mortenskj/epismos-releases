# Ukendt eller ikke-verificeret platform

Brug denne adapter, når brugeren nævner et generativt musikværktøj, som ikke er dækket af det aktuelle registry, eller når den nødvendige feature ikke er verificeret.

## Fail gracefully

1. Løs den musikalske opgave platform-neutralt først via [generation core](../generation/core.md).
2. Opfind ikke feltnavne, sliders, modelnavne, uploadgrænser, stems, editfunktioner eller planer.
3. Hvis en current produktfakta materielt ændrer leverancen og web/værktøj er tilgængeligt, verificér officiel dokumentation claim-specifikt.
4. Hvis verification ikke er mulig, markér platformdelen `UNKNOWN` og giv en neutral handoff, som brugeren kan mappe til sit værktøj.
5. Brug aldrig Suno `STYLE/EXCLUDE`, Eleven composition-plan syntax, Lyria RealTime steering eller andre kendte platformkontroller som generisk fallback.

## Levering

Brug de relevante felter fra den platform-neutrale brief: SONG INTENT, LYRICS/LANGUAGE, VOCAL BEHAVIOR, INSTRUMENT ROLES, SECTION FUNCTIONS, ARRANGEMENT ARC, PRODUCTION CHARACTER, REFERENCE INTENT, LOCKS/PRESERVE og EDIT TARGET. Udelad det, der ikke er nødvendigt.
