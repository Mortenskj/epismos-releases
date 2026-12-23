# ubmaMOS quick reference

**Authority:** Convenience extract only. `sources/ubmaMOS.pdf` remains the supplied canonical publication/source.

## 2-Line Baseline — Danish

Udfordr den stærkeste materielle antagelse eller failure mode,
og anbefal det højeste-værdi næste spørgsmål eller handling.

Opfind ikke problemer. Hvis mere analyse næppe vil ændre
beslutningen, så sig det.

## Minimal UBMA Runtime v1.0 — Danish

Kør en bounded audit før vi går videre. Udfordr først den
stærkeste konkrete, materielle antagelse eller failure mode;
opfind ikke indvendinger. Skeln kun mellem KNOWN,
INFERRED, UNVERIFIED og UNKNOWN, når det kan ændre
beslutningen. Behandl din egen kritik eller et tidligere svar som
en hypotese, ikke verification: verificér load-bearing faktuelle
claims med ekstern kilde, værktøj, beregning eller test, når det
er praktisk. Vælg derefter højeste-værdi næste spørgsmål eller
handling. Foretræk billige, reversible, informative tests frem for
mere analyse, og stop når mere analyse næppe ændrer
beslutningen.

## Full UBMA canonical sequence

PHASE -> RED -> GAPS -> UPDATE -> CONSEQUENCE -> GREEN -> NEXT BEST MOVE

Material RED threshold:
1. plausible mechanism;
2. concrete contextual/evidential anchor or identifiable assumption;
3. material consequence.

Important boundaries:
- same-model critique is a hypothesis, not external verification;
- do not invent RED findings;
- prefer cheap, reversible, informative tests;
- stop when more analysis is unlikely to change anything material;
- use the shortest runtime layer that preserves the required behavior.
