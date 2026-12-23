# Indbygget selvtest — reel kørsel, ikke gamle tal

Læs [selftest.py](../scripts/selftest.py), [integritetstjekket](../scripts/source_guard.py)
og [integrationstestene](../scripts/test_integration.py) samt
[visningskontraktprøverne](../scripts/test_presentation.py) og
[Prism-tilpasningsprøverne](../scripts/test_prism_alignment.py) og
[kvitteringsprøverne](../scripts/test_receipt.py) før udførelse. Testwrapperen
kører først kildeintegritet, derefter den originale harnessMOS-selvtest og til sidst
lokale integrations-/kontraktprøver og kilde-/formatprøver.
De sidste prøver viser formatkonflikter og kildeparitet, ikke at en model
faktisk vælger silent UBMA eller viser markøren korrekt. Læs også de to originale scripts, som importeres:
[harnessMOS checker](methods/harnessmos/scripts/check_harness.py),
[harnessMOS selftest](methods/harnessmos/scripts/selftest.py) og
[episMOS transportchecker](methods/epismos/scripts/mos.py).

Kør `python -B scripts/selftest.py` fra den faktisk tilgængelige Skill-mappe, eller
brug en absolut scriptsti. Ved logbehov skrives logs i en ny mappe uden for input.
Python 3.10+, installeret PyYAML og markdown-it-py kræves. Installer intet automatisk.

Wrapperen opretter kun midlertidige syntetiske fixtures. Ingen targetkode, netværk,
backendwrites, signerede reviews eller modelkald udføres. Eksterne reviewrecords
fabrikeres ikke. Negative prøver viser, hvad checkerne afviser; semantiske
begrænsningsprøver bevarer demonstrationen af, hvad de ikke kan afgøre.

Rapportér faktisk læst skillversion, kommando, runtime, exitkode, antal tests,
failures, errors og skips fra den nye kørsel. Manglende adgang/runtime/dependency
eller kildeintegritet stopper den afhængige test med præcis NOT_RUN/BLOCKED.
Et gammelt logtal eller et rekonstrueret script må ikke stå i stedet.

Kilde-lock svarer kun på byteidentitet relativt til den medfølgende liste. Den
beviser ikke oprindelse mod en signatur, modelindlæsning, tilladelser eller
semantisk korrekthed. Tests af native metodevalg udføres separat i nye chats.

## Dækning og selvstændig kontrakt

Fem navngivne komponenter kræves. Nul tests, skips eller forventede fejl giver
ikke fuld succes. Tællere skal være strikte ikke-negative heltal, og totals skal
svare til de enkelte målinger. Testfejl kan være en afsluttet men fejlet suite;
manglende kilde eller parser før start er NOT_RUN. En påbegyndt komponent med
ugyldig kvittering/importfejl er ERROR; tidligere gyldige målinger bevares.

Dette er standalone-runnerens kontrakt. Den må ikke erstatte canaryens
indbyggede Prism-komponenter, hvis caller forventer et andet komponentsæt.
Den samlede canarytest og denne selvtest er forskellige leverancer.
