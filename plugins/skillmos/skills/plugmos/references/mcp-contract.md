# MCP-kontrakt — behovsstyret reference

Referencebaseline: MCP 2025-11-25 fra rc2-kildegrundlaget. Kontrollér den faktisk negotiated/projektbundne version, når forskellen kan ændre implementationen.

## Transport og lifecycle
Streamable HTTP kan returnere JSON eller SSE; legitime sessions og server-notifikationer er ikke i sig selv en fejl og må ikke fjernes for at gøre systemet "stateless". Lokal stdio bruger proceskanaler; almindelige logs må ikke forurene protokol-stdout. Test med den nødvendige lifecycle for den valgte klient/SDK, ikke kun et manuelt POST.

## Tool-kontrakt
Bevar eksplicitte inputkrav præcist, herunder ranges, enum-værdier, cursor-format og andre protocol constraints. Tools annoncerer inputSchema; hvis outputSchema erklæres, skal structured output matche. Et schema-/JSON-PASS beviser ikke authorization eller end-to-end-adfærd.

## Private data og writes
Serveren håndhæver verificeret identitet, ejerskab og relevante scopes; client-sendt user_id, annotations eller session-ID er ikke authorization. Ved writes skal concurrency og usikkert udfald have en defineret strategi, fx expected revision og idempotency-key bundet til identitet, operation og payload. Test anden-brugers objekt, stale revision og kontrolleret retry med isolerede fixtures.

## Fejlisolation
Brug registreret endpoint, deployment/version og korreleret tid. Find første fejl i kæden: routing/TLS → HTTP/auth → protokol/lifecycle → tool → storage/ekstern API → UI. Cachede schemas eller en tom log uden korrekt host/tidsdækning er ikke root-cause-bevis.

Returnér små, stabile resultater med ID/revision/cursor efter behov. Undgå secrets og unødvendige payloads i logs.
