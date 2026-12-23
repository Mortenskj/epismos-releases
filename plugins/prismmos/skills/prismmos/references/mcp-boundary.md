# To adskilte overdragelsesveje

Pluginet er skills-only. Ingen MCP, OAuth eller signeret kvittering kræves for
almindelig transform, review, Full UBMA eller entydigt godkendt lokal udførelse.

Den særskilte episMOS MCP-runtime blev ved bygning inspiceret som version 0.4.0,
baseline 0.3.0, hardening-20260907-rc1. Den erklærer SIGNED_OPERATOR_RECEIPT_REQUIRED
for sin handoff. Den er ikke bundlet som server, og dette dokument er ikke et
kald eller løfte om adgang. Ved eksplicit MCP-bestilling skal aktuelle eksponerede
værktøjer/kontrakter læses og den valgte gate efterleves. Hvis utilgængelig, er det
MCP-trin NOT_RUN; skift ikke lydløst til en svagere gate.

Den medfølgende [offline transport](methods/epismos/references/handoff.md) er også
valgfri. Den kræver ekstern reviewerrecord for sin handoff, men recorden er
operator-attested, ikke kryptografisk autentificeret. Den transformerende model
må aldrig opfinde reviewer, verdict eller signatur. Offline handoff erstatter
ikke MCP's signerede kvittering. Ingen af dem godkender downstream-resultatet.

Metoderne og deres kilder er bevaret. Den nye chatindgang pålægger ikke brugeren
den gamle MCP-gate ved almindelige opgaver.
