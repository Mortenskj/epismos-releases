# Platformvalg og routing

Vælg platform efter den konkrete opgave og kun dokumenterede current capabilities. Kvalitetsrangér ikke platforme ud fra marketing, én generation eller community-hype.

## Når brugeren navngiver platformen

Læs [generation core](core.md), derefter kun den relevante adapter:
- [Suno](../platforms/suno.md)
- [Mureka](../platforms/mureka.md)
- [Google Lyria / Lyria 3.5 / Lyria RealTime](../platforms/google-lyria.md)
- [Eleven Music](../platforms/eleven-music.md)
- [Stable Audio](../platforms/stable-audio.md)
- [Udio](../platforms/udio.md)
- [andet/ukendt](../platforms/unknown-platform.md)

Læs [capability registry](capability-registry.yaml) kun når modelnavn, feature, inputtype, eksport/adgang eller anden FAST_MOVING produktfakta påvirker rådet.

## Når platformen ikke er valgt

Løs den musikalske opgave først og lever platform-neutral specification. Spørg kun efter platform, hvis valg af generator ændrer det nødvendige output. Ved platformanbefaling: sammenlign konkrete dokumenterede capabilities/constraints mod brugerens behov; undgå “bedst”, medmindre brugeren selv giver et kriterium og evidensen kan bære sammenligningen.

## Evidensgrænse

Officiel dokumentation kan bekræfte capability og dokumenteret workflow. Den bekræfter ikke automatisk:
- at funktionen er aktiv på brugerens konto/region/klient;
- at den giver bedre musik;
- at én slider/promptmetode er optimal;
- at samme syntax virker på andre platforme.

Ved dokumentations-/konto-konflikt: behandl brugerens observerede UI som account-specific observation og registryet som public-doc snapshot; gæt ikke årsagen.
