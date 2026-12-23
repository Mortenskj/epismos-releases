# Surface-kontrakt — native-first, ikke en renderer

Formålet er samme intention og færrest nødvendige indtastninger på tværs af surfaces, ikke et udokumenteret løfte om identisk UI.

## Kapabilitet og ærlighed
Skeln mellem dokumenteret platformstøtte, faktisk adgang i den aktuelle session, rendering og indsendt input. Fravær af et tool ved navn ask_user er ikke bevis for manglende native UI; native præsentation kan være en del af værtens svar.
Læs denne reference ved et surface-/kapabilitetsspørgsmål eller en konkret fejl, ikke som en opsætningsmenu før alle opgaver. Gæt ikke klient, model, workspace eller brugerens indstillinger.

Hvis den bestilte single-surface-mekanisme faktisk er tilgængelig, brug den direkte. En almindelig enkeltstående survey er ikke bevis for denne mekanisme. Er adgangen ukendt, må du ikke erklære den utilgængelig ud fra egen usikkerhed. Brug værtens faktisk eksponerede native præsentation, når den findes; opfind ikke markup eller API'er. En tidligere vellykket native interaktion i samme chat er positiv evidens, men ikke en garanti efter model-/klientskift.

Ved observeret fejl eller dokumenteret uunderstøttet mode: oplys begrænsningen kort og bevar målet. Click-first er standard. Skift ikke stiltiende til A/B/C-tekstvalg. Tilbyd højst én konkret vej videre, fx almindelig Chat på en understøttet model eller brugerens eksplicit valgte tekst-/talefallback. Ved native-only test: markér BLOCKED eller NOT_RUN og stop det afhængige forsøg. Uafhængigt bestilt arbejde må fortsætte.

## Dokumentationssnapshot 2026-10-09
OpenAI Help beskriver Intelligent UI i almindelig Chat med GPT-6 Sol/Luna, Instant til Extra High; ikke Pro/Astra, Work eller Voice. Det er dokumentation, ikke en test af denne plugin. Simple layout kan reducere interaktivitet uden at udelukke alle kontroller. Genkontrollér relevante foranderlige oplysninger ved nye fejl; gentag ikke research før hvert svar.

Pluginadgang på web, mobil, desktop og Codex beviser ikke Intelligent UI på hver af disse surfaces. Hold plugininstallation, skill-læsning, kontrolvisning og inputretur adskilt. Native survey på iOS, Android og desktop er hver især en separat acceptance-prøve.

## Overgange
Ved ny chat, klientskift eller genoptagelse: brug kun den tilgængelige samtale og de faktisk indsendte svar. Antag ikke at UI-state følger med. Tilbyd om nødvendigt én kort genoptagelsestekst med mål, bekræftede afklaringer og næste uafklarede punkt; den er ikke automatisk gemt eller sendt.
Voice og tekst kan kun være tydeligt valgte alternative inputformer uden click-first-paritet, ikke bevis for click-first paritet. Skift ikke model, indstillinger eller permissions på brugerens vegne.

## Primærkilder
- Intelligent UI: https://help.openai.com/en/articles/20001598-intelligent-ui-in-chatgpt
- Plugin-distribution: https://learn.chatgpt.com/docs/plugins

## Konkret fejlmelding
En kildebaseret begrænsning kan beskrives som sådan. Ved egen manglende levering: sig »Jeg har ikke kunnet levere den native formular i denne tur«, ikke »ChatGPT understøtter ikke formularer«. En fejlmelding er ikke et gennemført renderingforsøg. Ingen gentagne genindlæsninger eller samme uvirksomme forsøg uden et nyt konkret signal.

## Ret, pause og genoptag
»Tilbage« eller »ret det valg« ændrer kun den relevante afklaring. Bekræftede oplysninger, som stadig passer, skal bevares. Kan den eksisterende flade ikke redigeres/opdateres, er single-surface-prøven blokeret. En ny formular i en ny tur er ikke en acceptabel skjult erstatning.

»Pause« betyder ingen ny handling nu; »Annuller« afslutter det ventende flow. Genoptag kun ud fra faktisk tilgængelig kontekst, ikke et opfundet persistent sessionslager. En flytning fra mobil til web eller en ny tråd kan kræve den korte genoptagelsestekst. Del eller gem den ikke automatisk. Ingen garanti for cross-device UI-state.

Brug brugerens aktuelle sprog til spørgsmål, labels, fejl og submit-tekst. En ændring af sprog må ikke ændre svarenes betydning eller maskinelle IDs. Bevar et frit indtastet navn eller formulering ordret, når opgaven kræver det. Gør ikke engelsk til en skjult teknisk forudsætning.

## Kontrolspecifik accept
En tekst-input med dato-label er ikke kalenderaccept. Hold anmodet datatype, vist kontrol, faktisk åbnet vælger, valgt/fortrudt værdi og slutindsendt værdi adskilt. En native kalender-popup eller OS-sheet må vende tilbage til samme survey. Tastaturindtastning i et datofelt er en separat vej, ikke bevis for et klikvalg.

Et manglende date-picker-resultat i én prøve fastslår ikke, at hele klienten eller ChatGPT mangler funktionen. Oplys klient, mode og observation; genbrug ikke et lokalt browser-PASS som native accept. Ved uklart grundlag bruges NOT_VERIFIED frem for et opfundet capability-nej.
