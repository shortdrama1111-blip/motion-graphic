# Auditim i sinqertë — 2026-12-02

Videot e audituara (renderat finalë):
| Video | Format | Kohëzgjatja |
|---|---|---|
| `projects/cyberoz-15s/renders/cyberoz-16x9.mp4` | 16:9 | 15.0 s |
| `projects/epara-reel/renders/epara-reel-9x16-final.mp4` | 9:16 | 30.0 s |
| `projects/epara-lights-on/renders/FINAL-epara-qyteti-ndizet-9x16.mp4` | 9:16 | 19.2 s |

Metoda: contact sheet çdo 0.25 s (`*_sheet_01.jpg`), matje e lëvizjes kuadër pas kuadri
(`motion.py`: diferenca mesatare e pikselave, ndriçimi, kontrasti çdo 0.5 s), zbulim prerjesh,
loudness EBU R128. Kuadrot e plota: `trio.png`, `c1.png`.

## Numrat

| | cyberoz | epara-reel | epara-lights-on |
|---|---|---|---|
| Kohë pothuajse e ngrirë | **6.6 s nga 15 (44%)** | **13.0 s nga 30 (43%)** | 3.1 s nga 19 (16%) |
| Prerje / ndërrime skene | 0 | ~8 (1 në 3.7 s) | ~8 |
| Pauza më e gjatë pa lëvizje | ~1.0 s (disa herë) | **2.5 s në hapje (1.0–3.5 s), 2.5 s (4.5–7.0 s), 3.5 s në fund** | 1.5 s (3.0–4.5 s) |
| Kontrasti (std e ndriçimit) | **9–25 (shumë i ulët, gri-pastel)** | 17–70 | 20–58 |
| Loudness | −14.7 LUFS, LRA 5.1 | −14.0, **LRA 3.3** | −14.0, **LRA 2.5** |

## 7 arsyet pse dukemi një nivel më poshtë

### 1. Ka shumë kohë të vdekur
Te cyberoz dhe reel, gati gjysma e videos qëndron pa lëvizur. Reel-i hapet me 2.5 s ku nuk ndodh
asgjë: bileta del nga printeri dhe ngrin. Tek ekranet e rrjeteve, pikërisht aty njerëzit ikin.
Studiot e mira nuk e lënë kuadrin të vdesë asnjëherë, as kur teksti po lexohet. Kamera vazhdon
të lëvizë pak (push-in rreth 2–4% në sekondë), shtresat bëjnë parallax, dritat marrin frymë.
**Rregull i ri:** asnjë pauzë mbi 0.5 s pa lëvizje kamere ose lëvizje dytësore.

### 2. Çdo beat ka të njëjtën kornizë
- **cyberoz:** titulli lart dhe një kartë e vogël në qendër, gjashtë herë me radhë.
- **reel:** pyetja, pastaj objekti, pastaj stampa "PO!", katër herë me të njëjtin ritëm dhe të
  njëjtën madhësi.

Pas herës së dytë shikuesi e merr me mend vazhdimin. Profesionistët ndërrojnë shkallën në çdo
beat. Kalojnë nga makro (vetëm një rresht UI në të gjithë ekranin), në plan të gjerë, pastaj
te teksti si hero. **Rregull i ri:** dy beat-e radhazi nuk kanë kurrë të njëjtën shkallë ose
kompozim.

### 3. Kamera është e ngrirë dhe objektet janë të vegjël
Te cyberoz kartat zënë rreth 30% të kuadrit (`c1.png`) dhe pjesa tjetër është sfond pastel bosh.
Te reel elementet notojnë mes një sfondi rozë të madh. Videot e nivelit të lartë e mbushin kuadrin,
presin skajet e objekteve, kanë shtresa në plan të parë me blur dhe kamerën që kalon *nëpër*
skenë. Ne kemi skill-et për këtë (`threejs-continuous-camera`, `screen-to-world`,
`cards-off-screen-fan`), por në këto video nuk i përdorëm.

### 4. Ndriçimi: gjithçka ka të njëjtën vlerë
Kontrasti te cyberoz është 9–25. Teksti gri del mbi sfond pastel, kartat e bardha mbi sfond të
bardhë, pa dritë kryesore, pa hije të vërtetë, pa pikë fokusi. Duket i zbehtë dhe "template".
Te reel, gradienti rozë/vjollcë "Jo më." është i sheshtë dhe nuk ka thellësi.
**Rregull i ri:** në çdo kuadër duhet të jetë e qartë cila pikë është më e ndritshmja (hero), dhe
rreth saj gjithçka duhet të jetë më e errët. Duhen hije kontakti që rriten kur objekti ulet, dhe
rim light te objektet 3D.

### 5. Tranzicionet kalojnë përmes ekranit bosh
Në contact sheet duken kuadro bosh mes beat-eve: te cyberoz ndodh para çdo beat, te reel rreth
11.5 s dhe 15 s. Kjo është struktura e një prezantimi me slide: shuaj, pastaj ndez të renë.
Te punët e mira, një objekt nga skena A bëhet skena B (match cut, objekti që e çon shikuesin,
kamera që kalon brenda). E kemi bërë mirë te `epara-lights-on` (dritarja → dhoma), por jo te
dy të tjerat.

### 6. Ritmi nuk ka variacion
- **cyberoz:** 0 prerje në 15 s, me një ritëm të njëtrajtshëm të ngadaltë.
- **reel:** një ndërrim në 3.7 s, gjithmonë me të njëjtën gjatësi.

Studiot punojnë me "shpejt-shpejt-shpejt-NDALU". Kanë goditje 6–12 kuadro në pjesët me energji,
pastaj një pauzë të qëllimshme para logos. Kontrasti i ritmit është ai që krijon energjinë.

### 7. Zëri është i shtypur
LRA 2.5–3.3 LU do të thotë që gjithçka ka të njëjtin volum. Nuk ka heshtje para goditjes, ndaj
goditja nuk "bie". Duhen 150–300 ms heshtje ose dip para çdo goditjeje kryesore, dhe LRA rreth
5–8 LU.

## Shënime për secilën video

**epara-lights-on (më e mira jonë, rreth 70% e nivelit).** Ka energji, kamerë që lëviz, ide të
fortë. Problemet:
- Ndriçimi rozë i qytetit (12–13.5 s) duket si dy njolla të pikturuara sipër: elipsa me buzë
  të buta, të pavarura nga ndërtesat (`trio.png`, majtas). Duhet të ndizen dritaret një nga një,
  në ndërtesa reale, me përhapje në rrugë.
- 3.0–4.5 s është e ngrirë.
- Pilulat e UI ("Ditë e natë · 24/7") janë shumë të vogla për 9:16.

**epara-reel (rreth 45%).** Ideja (radha në bankë → "Jo më.") është e mirë, por:
- Hapja ngrin për 2.5 s.
- Shabllon i njëjtë 4 herë.
- Kalim nëpër ekran bosh.
- Fundi qëndron 3.5 s pa lëvizje.

**cyberoz (rreth 40%).** Pastër dhe korrekt, por i zbehtë:
- Kontrast shumë i ulët.
- Objekte të vegjël.
- Kamera e ngrirë.
- E njëjta kornizë 6 herë.
- Asnjë moment "wow".

## Prioritetet e rregullimit (sipas efektit)
1. Kamera gjithmonë në lëvizje dhe asnjë pauzë mbi 0.5 s → efekti më i madh, kosto e ulët.
2. Ndryshim shkalle në çdo beat (makro / i gjerë / tekst-hero) dhe objektet e mbushin kuadrin.
3. Kalim i ndriçimit: hero i ndritshëm, rrethina më e errët, hije reale.
4. Tranzicione me objektin që e çon shikuesin, në vend të shuarjes në ekran bosh.
5. Hartë ritmi: goditje të shpejta, pastaj një pauzë e qëllimshme, të lidhura me muzikën.
6. Zë me frymë: heshtje para goditjeve, LRA 5–8.

## Hapi tjetër i propozuar
Ritë-ndërtim i 8 sekondave të para të `epara-reel` si look test me rregullat e mësipërme, krah
për krah me origjinalin. Kur të vijnë videot referencë të përdoruesit, i masim me të njëjtin
`motion.py` dhe vendosim numrat e tyre pranë tonëve.
