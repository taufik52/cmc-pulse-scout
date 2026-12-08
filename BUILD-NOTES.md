# BUILD-NOTES — Pulse Scout (Build with CMC R2, track AI Agents)

Run: 9 Des 2026 ~05:00–05:30 WIB. Tenggat submit: 10 Des 2026 06:59 WIB.

## Yang selesai

- **Repo publik:** https://github.com/taufik52/cmc-pulse-scout (branch `master`,
  commit `0c3fde7`, terverifikasi via raw.githubusercontent.com).
- **Proyek `Pulse Scout`:** scout gaya agen untuk koin yang baru listing di
  CoinMarketCap. Adaptasi logika "New-pool scout" CoinGecko ke data CMC —
  kode baru, bukan copy-paste: endpoint, skema data, dan aturan skor
  ditulis ulang untuk CMC.
  - Endpoint: `listings/new` (feed utama), `global-metrics/quotes/latest`
    (konteks pasar), `trending/latest` (boost), `quotes/latest` (detail
    per koin, di client).
  - Skor: volume 24h, market cap, turnover (volume/market cap), momentum
    24h/7d, struktur supply (dilusi), umur listing. Verdict HOT/WATCH/SKIP.
  - Stdlib Python saja, tanpa dependensi. Threshold di `config/rules.json`.
- **Test: 19/19 lolos** (`python3 -m unittest discover -s tests`), tanpa network.
- **Mock run end-to-end jalan:** `python3 -m pulse.run --mock --limit 5`
  → brief `examples/brief-2026-12-09.md` (2 HOT, 1 WATCH, 2 SKIP), diberi
  stempel SAMPLE dengan jelas.
- **Jalur tanpa key diuji:** tanpa `CMC_API_KEY` program berhenti dengan
  pesan jelas (exit 2) + arahan ambil key gratis / pakai `--mock`.
- **Video demo 38 detik** (`demo/pulse-scout-demo.mp4`, 1280×720):
  walkthrough terminal yang di-render dari output ASLI `demo/run-demo.sh`
  (test lolos → mock run → cuplikan brief). Frame sudah dicek visual.
  Jujur dilabeli di `demo/DEMO-SCRIPT.md` sebagai render dari run mock.
- **Draf submission DoraHacks** di `SUBMISSION-DRAFT.md` (judul, deskripsi,
  track, endpoint, catatan API feedback, checklist gerbang).
- **Tidak ada key yang bocor:** tidak ada `.env` di repo, `.gitignore`
  menutup `.env`, tidak ada nilai key di file mana pun.

## Yang BELUM selesai (gerbang — butuh Cipoz)

1. **API key CoinMarketCap: TIDAK ADA.** Cek Secure Vault (metadata) +
   workspace + `~/.config`: tidak ada key/login CMC. Pro API terjangkau
   dari VM (401 tanpa key = expected), TAPI host sandbox
   (`sandbox-api.coinmarketcap.com`) TIDAK terjangkau dari VM ini
   (koneksi diputus egress proxy — 2x curl + urllib gagal). Akibatnya
   **belum ada satu pun live call** ke CMC dari build ini.
2. **Bukti live call belum ada.** Brief yang ada adalah SAMPLE (mock).
   Cipoz harus: buat akun gratis di https://coinmarketcap.com/api/
   (Basic, tanpa kartu) → isi `CMC_API_KEY` di `.env` → jalankan live run
   → brief live menggantikan brief SAMPLE. Lalu daftar DoraHacks dengan
   email yang sama supaya key naik ke Startup tier.
3. **Upload video demo ke YouTube** (file mp4 sudah ada di repo) + tempel
   link ke draf submission.
4. **Postingan X** dari HP Cipoz (link submission DoraHacks + video +
   #BuildwithCMC), lalu URL postingan ditempel ke form.
5. **Submit DoraHacks** sebelum 10 Des 2026 06:59 WIB.

## Penilaian layak submit

**LAYAK, dengan satu syarat: key + live run.** Kodenya selesai, teruji,
repo publik, video demo ada, draf submission siap. Yang mengganjal hanya
bukti live call — submission mensyaratkan "visible evidence of a real API
call". Begitu Cipoz memasang key dan live run jalan (±10 menit kerja),
semua syarat terpenuhi dan entri bisa disubmit jauh sebelum tenggat.
Tanpa live run, entri tetap bisa disubmit tapi lemah di kriteria
"Does it work" (30 poin) karena bukti yang ditampilkan hanya mock.

## Live run — 9 Des 2026 ~05:44 WIB (key connected)

- Key CMC terhubung via Secure Vault (custom.coinmarketcap; key info:
  plan 15.000 credits/bulan, 0 terpakai, reset 1 Jan 2027). Live run
  lewat connector helper (surrogate, key tidak pernah dibaca/dicetak).
- Temuan plan (terverifikasi live): free plan 403 untuk
  `/v1/cryptocurrency/listings/new` DAN `/v1/cryptocurrency/trending/latest`.
  Perbaikan: `client.listings_new()` fallback ke `listings/latest`
  sort=date_added desc; trending enrichment dilewati bila 403
  (run_live sudah menanganinya). Test tetap 19/19.
- Live run limit 20: **2 HOT (ZHIPUB 75, TENCENTB 70 — tokenized
  bStocks, listed 30 Nov), 0 WATCH, 18 SKIP; 1 credit terpakai.**
  Brief live: `examples/brief-2026-12-09-live.md`. Market context live:
  total cap $1.724,91B, 24h volume $65,80B.
- README + SUBMISSION-DRAFT diperbarui dengan bukti live + catatan
  API feedback (403 plan). Sisa gerbang: upload video YouTube, post X,
  submit DoraHacks sebelum 10 Des 06:59 WIB.

## Video demo live — 9 Des 2026 ~05:46 WIB

- Video demo direkam ulang dari LIVE run (bukan mock): `demo/run-demo-live.sh`
  (test 19/19 + live run limit 20 + cuplikan brief) → `demo/render-live-video.py`
  → `demo/pulse-scout-demo.mp4`, 45,3 dtk, 1280x720, 10 fps, 288 KB.
  Setiap baris di layar adalah output program asli, termasuk baris jujur
  `trending failed (HTTP 403)`. Frame dicek visual (awal/tengah/akhir).
  Commit eca4ecd, sudah push.
- Sisa gerbang (butuh browser + tangan Cipoz): upload video ke YouTube
  channel "cape dong" sebagai Unlisted; registrasi DoraHacks (email akun
  CMC diasumsikan capedong6@gmail.com — BELUM terverifikasi); isi draf
  submission; post X dari HP Cipoz; submit final sebelum 10 Des 06:59 WIB.
