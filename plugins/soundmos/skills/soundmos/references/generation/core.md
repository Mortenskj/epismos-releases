# Platform-agnostisk generation core

Brug dette lag, når musikalsk intention skal omsættes til et generativt værktøj. Det beskriver musikken; platformadapteren beskriver transporten.

## Fælles brief

Indfang kun det, opgaven behøver:
- song intent og følelsesretning;
- sprog, perspektiv og centrale betydnings-/lockkrav;
- lyrics eller instrumental status;
- hook/melodisk funktion uden at opfinde en eksisterende melodi;
- meter/puls/groove og harmoni, når det faktisk styrer resultatet;
- vokaladfærd: register, klang, artikulation, nærhed, frasering og relation mellem stemmer;
- instrumentroller: hvem gør hvad og hvornår;
- sektionsfunktion og arrangement arc;
- production character: rum, tekstur, dynamik og prioritet;
- reference intent: hvilke mekanismer skal overføres, ikke hvilken signatur skal kopieres;
- edit target og det materiale der skal bevares.

Brug diagnosen før transporten: USER SIGNAL → AVAILABLE EVIDENCE → FAILURE LAYER → DIFFERENTIAL DIAGNOSIS → SMALLEST INFORMATIVE INTERVENTION → PLATFORM TRANSLATION → QA → STOP.

## Evidens- og craft-guards

- Repetition, synkopering, harmonic expectation og andre craftvariable er kontekstuelle værktøjer, ikke doseringsformler.
- “Humanisering” betyder stilfulde relationer; tilfældig timing er ikke default-løsning.
- Mode er ét følelsescue blandt flere; brug ikke emotion=chord-tabeller.
- Naturligt sprogligt tryk skal vurderes mod musikalsk accent, når melodisk grundlag findes; samme stavelsesantal er ikke samme prosodi.
- Sangbar adaptation optimerer betydning, naturligt målsprog og prosodi; samme-melodi-verifikation kræver konkret melodi/noter/audio.
- Diagnose før processor: maskering → undersøg arrangement/kilde/balance før automatisk EQ; dynamik → undersøg performance/arrangement/automation før compressor.
- Ingen universelle EQ-, compression-, LUFS- eller stereo-width-opskrifter.

## Iteration

Bevar god state, når hovedidentitet/performance fungerer. Lokal reparation er en stærk workflow-heuristik, ikke en universel kvalitetslov: brug den kun ved et faktisk afgrænset problem og en platform, der dokumenteret understøtter en egnet edit. Ved A/B-læring ændres få hovedvariable, så forskellen er informativ. En bedre generation isolerer ikke kausalitet uden kontrolleret test.

## Output før adapter

En platform-neutral handoff kan bruge:

SONG INTENT
LANGUAGE / LYRICS
HOOK / MELODIC FUNCTION
PULSE / HARMONY
VOCAL BEHAVIOR
INSTRUMENT ROLES
SECTION FUNCTIONS
ARRANGEMENT ARC
PRODUCTION CHARACTER
REFERENCE INTENT
LOCKS / PRESERVE
EDIT TARGET

Udelad tomme felter. Dette er en arbejdsrepræsentation, ikke et krav om identiske UI-felter på platformene.
