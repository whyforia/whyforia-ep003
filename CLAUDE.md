# CLAUDE.md — Whyforia ep. 003 (Gen Z și munca în era AI)

Regulile generale, vocea, uneltele și istoricul: `whyforia/whyforia-core`, `CLAUDE.md` (sursa de adevăr). Aici: deciziile episodului.

## 0. Episodul
| | |
|---|---|
| Subiect (ales de proprietar, 9 dec 2026, 21:39) | **Gen Z și munca în era AI**: de ce tinerii nu-și mai găsesc primul job; AI a luat „prima treaptă” |
| Titlu (ales de proprietar, 9 dec 2026, 21:51) | **Why Gen Z Can't Get a Job (It's Not Laziness)** — fișa de fapte trebuie să susțină „not laziness”; dacă nu, revenim la proprietar înainte de script |
| Fapte și surse | `research/ep003-facts.md` (S1–S10, prima trecere 9 dec 2026; titlul „not laziness” se susține) |
| Research de subiect | `research/ep003-topic.md` (cerere, sugestii de căutare, 5 filtre, 20 de titluri, schițe de thumbnail) |
| Confirmare | **confirmat la citirea 2 (10 dec, 00:35): tema e vie** (Hawk Live ~3,4k vizualizări/oră) |
| Thumbnail | **B „REJECTED BY AI”** (ales 9 dec 2026, 21:42), personajul cu părul vizibil, coadă castanie; test A/B doar B (fată) vs B2 (băiat); A (2017 vs 2027) respins (`thumbnails/make_ep003_sketch.py`) |
| Script | `episodes/003-gen-z-cant-get-a-job.md` (v3, 9 dec 2026: draft + claritate + retenție) |
| Replici | `sound/ep003/ep003_lines.json` (108 replici, mix 8:37) |
| Plan vizual | `plans/ep003-visual.md` (scara, ușa, robotul de la ușă, 7 scene-cheie) |
| Kit grafic | pornit din `kit02` (ep. 002, personaje cu gură) |

## Jurnal
| Data | Ce |
|---|---|
| 2026-12-09 | Repo pornit; research de subiect + 20 de titluri + 3 schițe de thumbnail (ambalajul înaintea scriptului) |
| 2026-12-09 | **Thumbnail ales (proprietarul, 21:42): B „REJECTED BY AI”**, cu personajul fără nimic pe cap, părul vizibil (coadă castanie, `hair_style="pony"`); A (2017 vs 2027) rămâne a doua variantă pentru testul A/B |
| 2026-12-09 | **A (2017 vs 2027) respins de proprietar (21:50).** Testul A/B: doar B (fată, coadă castanie) vs B2 (băiat, aceeași compoziție) |
| 2026-12-09 | **Titlu ales (proprietarul, 21:51): „Why Gen Z Can't Get a Job (It's Not Laziness)”** — expresia căutată la început, pereche cu thumbnail-ul „REJECTED BY AI”, în serie cu titlul ep. 002 |
| 2026-12-09 | Fișa de fapte, prima trecere: S1 Stanford „Canaries” (aug 2026: −19% relativ, mai puține angajări de tineri, nu concedieri), S2 NY Fed (T3 2026: șomaj 5,2%, subocupare 42,5%), S3 SignalFire, S4–S5 Handshake (23 de aplicări/job, dublu față de 2023), S6 NACE, S7–S8 AI care respinge CV-uri, S9 MIT Iceberg, S10 contra-argumente. Titlul se susține dacă spunem cinstit că AI nu e singura cauză |
| 2026-12-09 | Fișa de fapte verificată la sursă (22:05): SignalFire 2026 −65% (Tech Majors) / −76% (startup-uri) vs 2019 confirmat; „23 de aplicări/job” nu e public la Handshake → în script „aproape dublu față de 2023” din rapoartele publice Handshake (+64%, apoi +24%); NACE final +5,6% (primăvara 2026), nu +1,6% |
| 2026-12-09 | Script v1 (draft, ~1.300 de cuvinte, 8 părți): Zoe (fata din thumbnail) respinsă de AI în 1 minut, Leo (junior cu „3–5 ani experiență”), prima treaptă, robotul de la ușă, „aplică mai mult”, partea cinstită (nu doar AI), noua primă treaptă, final cu un om, nu un filtru |
| 2026-12-09 | Script v3: claritate (fără jargon „exposed”, propoziții întregi pe replică, max 2–3 cifre pe secțiune: 16% → „una din șase”, 42,5% → „peste patru din zece”) + retenție (harta „next ten minutes”, cârlige la finalul secțiunilor 1, 3, 5, re-captare la jumătate „the number that answers the title”) |
| 2026-12-09 | Script lungit la ~1.400 de cuvinte (v3 avea ~1.150 rostite ≈ 7 min, sub pragul de 8): MIT Iceberg, interviul lui Leo, Zoe barista, scaunele muzicale, ce nu poate face AI. Workflow-urile și uneltele de voce copiate din ep. 002; pornite LanguageTool și vocea (`tts-parallel.yml`, CPU, gratuit) |
| 2026-12-09 | LanguageTool: o corectură reală (twenty-five-year-olds); restul alarme false. Plan vizual scris cât se generează vocea |
| 2026-12-09 | Voce verificată pe două modele ASR: b13 („companies” auzit „company”) și h5 („rung” auzit „wrong”) reformulate. Primul mix 8:06 (vocea mai rapidă decât estimarea) → +5 replici (a10b, c4b, e5b, f5b, g7b) și pauze 0,6 s / 2,0 s între capitole: **mix 8:37**. 108 scene + ecran de final (`scenes_ep003.py`), 151 de cadre ≤ 5 s. Randare 1080p pornită |
| 2026-12-10 | **Corecturi după previzualizarea `ep003-render-2` (proprietarul, 00:51):** (1) **coate rupte** (antebrațul îndoit înapoi la shrug, wave, arms_up): în `kit02._arm` cotul doar se flexează (unghi 0..2,7), pozele shrug/wave refăcute; (2) **nicio scenă repetată cu zoom**: 41 de replici aveau a doua jumătate = același desen mărit → 41 de desene noi (`part0`/`part1` în `scenes_ep003.py`), iar `ep003.check()` oprește randarea la orice reframe; (3) **texte peste capete** (d7 „2-5 YEARS”, e1 „TRY HARDER!”) mutate; `scripts/audit_frames.py` verifică acum și baloanele. Audit: 0 probleme |
| 2026-12-10 | **4K aprobat de proprietar (01:10):** după randarea 1080p cu corecturi (verificată), se pornește `render-episode.yml` cu `scale=2` |
| 2026-12-10 | **4K final: Release `ep003-render-5`** (`whyforia_ep003_scale2.mp4`, 640 MB, 8:37, -14,1 LUFS), cu scena h8 corectată (băiatul din spatele lui Zoe scos, proprietarul 01:21). `ep003-render-4` = 4K vechi, fără corectura h8 |
| 2026-12-10 | **Upload pe YouTube (11:38):** video `wiqk21XuOFU` (4K, `ep003-render-5`, verificat după mărime: 640.341.810 octeți), **privat**. Completat: titlul, descrierea cu capitole + surse, 14 tag-uri, English (UK), Education, AI use = Yes, locuri/concepte automate oprite, **test A/B thumbnail B (Zoe) vs B2 (Leo)** (`thumbnails/final/`), subtitrarea EN (`episodes/publish/003-captions-en.srt`, 200 de replici, publicată). Rămân: ecranul de final, cele 14 limbi, playlistul și publicarea (decizia proprietarului) |
| 2026-12-10 | Ecran de final pus (abonare + „Best for viewer”). **Playlist nou „Gen Z, Explained”** (public, cu ep. 002 și ep. 003; proprietarul, 11:42). **Ep. 003 trecut pe unlisted** (proprietarul, 11:46), nepublicat. Traduceri: titluri/descrieri în `episodes/publish/003-translations.json`, subtitrări în `captions003/` (ro, es, pt-BR, de gata; restul în lucru), verificate cu `scripts/build_captions_ep003.py` |
| 2026-12-10 | **Cele 14 limbi puse în Studio (12:30):** titlu + descriere + subtitrare, toate „Published” (ro, es, pt-BR, de, fr, it, pl, tr, ru, id, vi, hi, ja, ko). Subtitrările: `captions003/003-captions-<lang>.srt`, verificate (0 erori). Ep. 003 rămâne unlisted, nepublicat; regula nouă: upload direct unlisted/public (whyforia-core) |
| 2026-12-13 | **Ep. 003 PUBLIC** (proprietarul, ~14:58): `wiqk21XuOFU` trecut din unlisted pe public |
| 2026-12-15 | **Test A/B înlocuit (00:47) după research-ul de thumbnail:** B (Zoe, vechi) + J1 „“JUST TRY HARDER.”” + J2 „“LAZY.”” (Zoe plângând sub aplicări REJECTED). Testul B vs B2 nu avea încă rezultate. `thumbnails/final/ep003_thumb_J*.png` |
| 2026-12-25 | **Ambalaj nou (proprietarul, 17:33 și 18:18):** „112 APPLICATIONS | An Animated Short Film” + thumbnail „NOBODY READ IT.” (`whyforia-core/thumbnails/night_v1/`); testul A/B vechi oprit; titlul tradus în toate cele 14 limbi (ex. ro „112 APLICĂRI | Un scurtmetraj animat”), descrierile neschimbate |
