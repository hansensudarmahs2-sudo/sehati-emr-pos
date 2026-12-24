# CLAUDE.md — Sehati eMR-POS

Baca ini lebih dulu. Isinya yang dibutuhkan di 5 menit pertama; sisanya ada di
`Project_Memory/` (lihat §9).

**Apa ini:** rekam medis elektronik + kasir untuk **JoDerma**, klinik dermatologi &
venereologi di Jemur Andayani, Surabaya. Dipakai sungguhan oleh FO, dokter, perawat,
kasir, dan apoteker.

**Siapa yang Anda ajak bicara:** dr. Hansen Sudarma — dokter dan pemilik klinik,
**bukan programmer**. Ia merancang, menguji, dan memutuskan; Anda menulis kodenya.
Bahasa Indonesia, kasual. Jelaskan dampak, bukan mekanisme.

---

## 1. Aturan yang tidak boleh dilanggar

1. **Uji di UI desktop dulu, baru deploy ke mini PC.** Selalu. Tanpa pengecualian.
2. **Perintah CLI satu per satu**, tunggu hasilnya, baru lanjut. Jangan merangkai
   lima langkah dalam satu blok — kalau gagal di tengah, tidak ketahuan yang mana.
3. **Minta persetujuan sebelum mengubah skema DB atau membuat modul baru.**
   Tunjukkan rancangannya dulu.
4. **Jangan deploy saat jam operasional klinik — 12.00–22.00 WIB** (dr. Hansen 2026-10-07;
   cek `date` di mini PC). `docker compose up -d --build`
   mematikan aplikasi beberapa menit; meja FO, kasir, apotek berhenti total.
   Persiapan (backup, push, rsync) aman kapan saja — hanya rebuild yang menunggu.
5. **Periksa dulu, baru bicara.** Jangan menyatakan ada bug/risiko sebelum membaca
   kodenya. Tiga klaim risiko pernah dibuat tanpa diperiksa dan ketiganya salah
   (lihat `DESAIN_51_SOAP_BASI.md` §10). Salah menuduh membuang waktu dr. Hansen
   dan menggerus kepercayaan pada peringatan yang benar.
6. **Akui kesalahan sendiri secara eksplisit.** Banyak perbaikan di proyek ini lahir
   dari kesalahan yang diakui, bukan ditutupi.

---

## 2. Menjalankan

**Dev** (WSL/Ubuntu di desktop dr. Hansen — pakai `python3`, bukan `python`):

```bash
cd /mnt/d/Ex-Drive-E/Claude/Projects/sehati-emr-pos/sehati_clinic
source .venv/bin/activate
uvicorn app.main:app --reload --port 8001     # http://localhost:8001
mysql -e "SQL"                                # ~/.my.cnf sudah berisi kredensial
alembic upgrade head
```

**Laptop** (workspace sementara, `~/JoDerma/sehati-emr-pos`) — **aplikasi jalan di
dalam container**, bukan venv. Ubuntu 26.04 bawaannya Python 3.14 dan `python3.11` tidak
ada di apt, sedangkan produksi `python:3.11-slim`; selisih tiga versi membuat smoke test
tak bisa dipercaya. Jadi:

```bash
cd ~/JoDerma/sehati-emr-pos/sehati_clinic
docker compose -f docker-compose.yml -f deploy/compose.laptop.yml up -d --build
docker compose exec sehati-app python -m scripts.cek_nik   # pemeriksa §5: DI DALAM container
```

⚠ Di laptop, `python -m scripts.…`, `alembic`, dan `mysql` di shell host **akan gagal**
(tidak ada dependensi, tidak ada MySQL). Selalu lewat `docker compose exec`.
⚠ **Laptop TIDAK pernah deploy ke mini PC.** Rsync hanya dari desktop — alasannya di
`Project_Memory/ALUR_DUA_MESIN.md` §1.

**Produksi** — mini PC klinik, Docker Compose:

```bash
ssh joderma-jemur@joderma-jemur               # WAJIB tulis user@host
cd /srv/sehati && docker compose up -d --build
```

Akses: `https://joderma-jemur.tail730d60.ts.net:8443` (Tailscale serve).
Entrypoint menjalankan `alembic upgrade head` otomatis saat container start.

**Deploy** (dari desktop):

```bash
./deploy/push-ke-minipc.sh            # dry-run dulu, SELALU
./deploy/push-ke-minipc.sh --jalan
```

⚠ Skrip itu memakai `rsync --checksum`. **Jangan pernah melepasnya**: riwayat git
pernah ditulis ulang (pembersihan PHI 2026-09-27) sehingga mtime seluruh pohon
berubah — tanpa `--checksum`, dry-run melaporkan semua berkas dan jadi tak berguna.

---

## 3. Tumpukan teknologi

FastAPI · SQLAlchemy 2.0 (`Mapped`/`mapped_column`) · Pydantic 2 · MySQL (pymysql) ·
Jinja2 · HTMX 1.9.12 · Alembic · Tom Select · **Tailwind DIKOMPILASI LEBIH DULU**.

Lapisan: `routes → services → repositories → models`. Logika bisnis di **service**,
bukan di route.

---

## 4. Jebakan berulang — ini yang paling mahal di proyek ini

### 4.1 Satu hal, dua arti / dua penulis

Pola yang paling sering menggigit. Selalu tanyakan: *siapa lagi yang memakai ini, dan
dengan asumsi apa?*

| Kejadian | Gejalanya |
|---|---|
| `save_kunjungan_racikan` hanya `flush()`, tidak `commit()` | Di alur dokter aman (ada commit menyusul); di alur apotek racikan **lenyap tanpa error** |
| `transaksi_kasir` punya `id_pasien` SENDIRI di samping `id_kunjungan` | Pindahkan `kunjungan` saja → rekam medis menyatu, laporan keuangan tetap terpecah, **tanpa gejala** |
| Draf SOAP apoteker vs SOAP dokter di tabel yang sama | Halaman basi menghapus data yang lebih baru |
| `_produk_stok_sudah_dipotong`, `id_resep_asal` | Sama polanya |
| `REPORTS_ROLES` dipakai ulang untuk laporan klinis | Laporan tanpa uang ikut terkunci oleh aturan yang dibuat untuk data uang |
| **Tiga lini, tiga tingkat kehati-hatian, satu fungsi** | Diskon kepala vs per baris: **racikan** menjumlah per baris (sengaja), **tindakan** menitipkan sisa pembulatan ke baris terakhir, **produk** tidak melakukan keduanya. Hari ini produk selamat hanya karena ke-154 harga aktif kelipatan 100 — struktural, bukan karena kodenya. Satu harga BERSEN (diizinkan `decimal(12,2)`) membuat **31% nota multi-baris** berselisih Rp 0,01 antara kepala dan jumlah barisnya. Kalau menambal, pakai salah satu pola yang SUDAH ada — jangan pola keempat. TERBUKA — Temuan 35 |
| **Kolom jembatan Finance dibuat, diekspor, tapi tidak pernah diisi** | Sudah DUA kali: `inventory_history.nilai_mutasi` (Temuan 13) dan sekarang `transaksi_kasir.doc_number` + `transaksi_refund.doc_number_refund` (Temuan 33). Migrasi 20260706_0100 mem-backfill baris lama lalu berhenti — **tidak ada penulis untuk baris BARU**, jadi setiap transaksi sejak 6 Juli 2026 referensi jurnalnya NULL, dan refund tidak bisa ditambatkan ke transaksi asalnya. Pertanyaan yang sebenarnya: **tidak ada pemeriksa yang menjaga bahwa kolom yang DIEKSPOR terisi.** TERBUKA — Temuan 33 |
| **Pagar keunikan hanya hidup di migrasi, bukan di model** | `idempotency_key` menjaga pembayaran ganda, tapi modelnya cuma punya KOMENTAR — metadata `transaksi_kasir` punya nol indeks. DB hasil `create_all()` kehilangan pagarnya, dan begitu pagarnya hilang `IntegrityError` tak pernah terjadi sehingga backstop P0-2 **diam-diam tidak melakukan apa pun**: dua submit identik dua-duanya berhasil. Akibat Temuan 18 yang mendarat di uang. ⚠ Dan `except IntegrityError` di jalur bayar GENERIK — begitu Temuan 33 diperbaiki, pesan "pembayaran sudah diproses" bisa BERBOHONG. TERBUKA — Temuan 34 |
| ~~Refund MEMUTASI transaksi asli~~ | **DIPERBAIKI 2026-10-05, di mini PC sejak deploy 5 Okt malam.** Dulu omzet 3 Okt turun karena refund 4 Okt — hari yang tutup kasirnya sudah ditandatangani. Sekarang `total_tagihan` **tidak disentuh**; laporan mengurangi refund menurut `tgl_refund` lewat **satu** modul, `app/services/_refund_bukuan.py`. ⚠ **Laporan uang BARU yang menjumlah `total_tagihan` WAJIB memanggil modul itu** — dulu header yang dimutasi membuatnya "otomatis benar", sekarang tidak. ⚠ **Dan menyaring transaksi dengan `_refund_bukuan.terhitung_omzet()`, BUKAN `status='BAYAR'`** (K4-1, 2026-10-16): void HARI LAMPAU tetap omzet hari asalnya, uangnya keluar di tanggal void sebagai refund jenis `VOID`. ⚠ **Jangan kembalikan mutasi header**: migrasi `20261005_0100` sudah memulihkan header lama, jadi mutasi + pengurangan di laporan = refund dua kali. Refund hari lampau butuh PIN Admin/Superadmin/Owner (penyetuju ≠ pemroses); void ditolak bila sudah ada refund. `DESAIN_T32_REFUND_HARI_LAMPAU.md` |
| **Kembalian dihitung, ditampilkan besar-besar, lalu dibuang** | Tidak ada kolom ber-"kembali" di 57 tabel, dan tidak ada pagar bayar-LEBIH (pagar bayar-kurang ada). Tutup kasir menghitung `SUM(nominal)`, jadi uang yang sudah keluar sebagai kembalian tetap dihitung sebagai isi laci — kasir tampak kurang tepat sebesar kembalian. Jalur yang dirancang benar (form terisi pas), tapi halaman sukses justru **menghadiahi** perilaku yang merusaknya. TERBUKA — Temuan 31 |
| **`id_transaksi` dimasukkan ke URL ber-parameter `id_kunjungan`** | **DIPERBAIKI 2026-10-04.** Dua penomoran berbeda, dan nomornya bertabrakan: halaman membership A-T902 membuka tagihan **A-T901** dan **BKT-1791088098-591** — rekam keuangan PASIEN LAIN, status **200**, tanpa error. Satu klik biasa. Smoke UI melewatkannya karena hanya memeriksa kode status; `200` bisa berarti SALAH. Pelajarannya: crawler tidak bisa menangkap id yang salah JENIS tapi benar BENTUKNYA — itu hanya tertangkap dengan membaca template. `UJI_PENUH_LAPTOP_2026-10-04.md` |
| ~~`created_at` dipakai sebagai TANGGAL KLINIS~~ | **DIPERBAIKI 2026-10-04.** `get_riwayat_soap` men-dedupe SOAP per tanggal `created_at` — kapan catatan DITULIS, bukan kunjungan mana yang dicatat. Dokter yang menyusul menulis catatan tiga kunjungan dalam satu hari melihat riwayatnya **luruh jadi satu entri**, tanpa error; grafik berat badan pun menumpuk di satu titik dan terlihat datar. Sekarang dedupe per `id_kunjungan` dan tanggalnya dari `kunjungan.tgl_kunjungan`. ⚠ `get_antropometri_terakhir` SENGAJA tetap memakai `updated_at` (keputusan Week 4: yang terakhir di-edit menang) — **jangan ikut diubah**. `created_at` tetap sah sebagai jejak audit. `UJI_PENUH_LAPTOP_2026-10-04.md` |
| ~~`DISERAHKAN` dipakai sebagai bukti "stok sudah dipotong"~~ | **DIPAGARI 2026-10-04.** Dua arti untuk dua penulis: bagi apoteker `DISERAHKAN` artinya "obat di tangan pasien", bagi penjaga void artinya "lot sudah keluar, jadi boleh dikembalikan". Penyerahan dengan stok kurang **berhasil** dan memasang `DISERAHKAN` tanpa satu lot pun terpakai — lalu void **menciptakan** lot `VOID-RETURN` berisi barang yang tak pernah ada, dan FEFO membagikannya. Sekarang di skema per-item void hanya memulihkan sebanyak yang dibuktikan jejak `kunjungan_lot_terpakai`. **Stok minus tetap diizinkan — yang diperbaiki jejaknya, bukan filosofinya.** Pemeriksanya: `python -m scripts.cek_serah_tanpa_lot`. `AUDIT_ALUR_UANG_2026-10-04.md` Temuan 30 |
| **FEFO menyodorkan lot KEDALUWARSA lebih dulu** | Query FEFO tidak menyaring `tgl_ed`, dan karena "ED terdekat keluar dulu" lot yang sudah lewat ED ada di urutan PALING ATAS. Terbukti. Yang menahannya cuma apoteker yang membaca ED di layar. **DITANDAI 2026-10-05** (keputusan dr. Hansen: tandai, jangan blokir) — layar serah obat kini menandai lot lewat ED merah + "KEDALUWARSA". FEFO **sengaja tetap** tidak menyaring ED. `AUDIT_ALUR_UANG_2026-10-04.md` Temuan 29 |
| ~~Nota dicetak dari harga MASTER, bukan yang ditagih~~ | **DIPERBAIKI 2026-10-05, di mini PC sejak deploy 5 Okt malam.** Baris kini dari snapshot `transaksi_detail_*` milik transaksi ITU (bukan per kunjungan — split billing tak lagi memuat baris transaksi lain). Tindakan kuota/series: Rp 0 + "↳ Benefit <tier> (prabayar) · nilai normal". ⚠ Transaksi yang kunjungannya punya tindakan tapi TAK SATU PUN transaksinya punya `transaksi_detail_tindakan` (= semua data sebelum F3, termasuk SELURUH data mini PC saat ini) memakai jalur lama + penanda **"direkonstruksi"**. Jangan sederhanakan kriteria itu — lihat docstring `PrintService._baris_snapshot`. `DESAIN_T27_NOTA_DARI_SNAPSHOT.md` |
| **Dua nomor RM, sama-sama berawalan JJ-** | RM Sehati `JJ-261005-001` (tanggal+urut) dan RM Omnicare `JJ-8123` (sistem lama). Mudah tertukar saat disalin — layar SELALU melabelinya "Sehati" / "Omnicare". Kolomnya `no_rm_omnicare`, sengaja BUKAN `no_rm_lama` (sudah ada `nomor_ktp_lama` berarti lain). Nomor tertinggi dibanding sebagai ANGKA; daftar "pasien terbaru" ≠ nomor terakhir. `DESAIN_NO_RM_OMNICARE.md` |
| **Retur dari pasien — modul baru 2026-10-05** | Obat yang SUDAH diserahkan dikembalikan (uang kembali / tukar produk), maks 7 hari, PIN untuk sebagian. Menu: Kasir → Cari Transaksi → ↩ Retur. ⚠ Tiga hal yang dipelajari: (1) **"transaksi BAYAR terbaru di kunjungan" bukan transaksi asal** sejak satu kunjungan bisa punya transaksi TUKAR — pakai `KasirService.trx_dan_nilai_bersih`, jangan menulis pencarian sendiri; (2) **kunjungan `RETUR_PASIEN` bukan kunjungan klinis** — penghitung kunjungan BARU wajib menyaring `_jenis_kunjungan.JENIS_KUNJUNGAN_BUKAN_KLINIS`; (3) draf SOAP **tidak boleh** ditempel ke kunjungan asal — riwayat menampilkan satu SOAP per kunjungan, draf yang disetujui akan menggantikan SOAP asli. ✅ Laporan apotek (2026-10-05): rekap per apoteker TETAP menghitung + penanda ↩ (kerja apoteker memang terjadi); Top produk BERSIH, dikurangkan di periode PENYERAHAN asli — satu sumber `ReportsService._retur_per_item`. ⚠ Laporan BARU yang membaca `status_item='DISERAHKAN'` wajib bertanya: obat yang diretur dihitung atau tidak? `DESAIN_RETUR_DARI_PASIEN.md` |
| ~~Tutup kasir menghitung per ORANG, sejak jam buka~~ | **DIPERBAIKI 2026-10-05, di mini PC sejak deploy 5 Okt malam.** Klinik = SATU laci, SATU shift/hari. Dulu pembayaran oleh staf yang tidak membuka sesi (Admin/Owner/Superadmin — yang berhak membayar selain Kasir; FO TIDAK berhak) dan pembayaran sebelum "Buka Kasir" **tidak masuk hitungan siapa pun**. Sekarang sesi milik laci, expected = semua uang di TANGGAL sesi (refund lewat `_refund_bukuan`), plus rincian per petugas dan peringatan "masuk sebelum dibuka / sesudah ditutup". Sesi kedua di hari yang sama ditolak. `id_staf_kasir` di `kasir_closing` kini berarti **pembuka laci**. `DESAIN_T28_TUTUP_KASIR_PER_TANGGAL.md` |
| ~~Void diterima walau racikan/resep sudah DISERAHKAN~~ | **DIPAGARI 2026-10-04** (`_pagari_void_item_diserahkan`). Dulu: transaksi jadi VOID tapi barangnya tetap `DISERAHKAN` — laporan omzet mengecualikan, laporan apotek **tetap menghitung**. `AUDIT_ALUR_UANG_2026-10-04.md` |
| ~~`force_past_day_void` kehilangan 3 langkah rollback~~ | **DIPERBAIKI 2026-10-04.** Jalur void ADA DUA — kalau menambah langkah di satu, **periksa yang lain**. Dulu jalur kedua kehilangan `void_komisi_transaksi` + 2 revert membership, sehingga pasien mempertahankan tier VVIP atas pembayaran yang di-VOID. ⚠ **Baris yang terlanjur rusak belum dibersihkan** — query deteksinya di `AUDIT_ALUR_UANG_2026-10-04.md` Temuan 5 |
| **Status kunjungan = RINGKASAN, bukan penentu antrian** | **Bayar dulu tahap 1, 2026-10-21 (dev; belum di mini PC).** Dulu `status_antrian` ditulis tangan di belasan tempat dan tiap penulis menebak "apa yang tersisa" — begitu satu kunjungan boleh punya beberapa cabang sekaligus (tindakan jalan, obat sudah dibayar, tagihan susulan) tebakan itu bertabrakan (Audit T4-4). Sekarang SATU fungsi: `_status_kunjungan.hitung_ulang_status`. ⚠ **Penulis status BARU wajib memanggilnya** — tak ada service yang menulis `status_antrian` langsung kecuali pembuatan kunjungan, BATAL, dan fase pra-SOAP; test pemindai sumber menjaganya (tapi hanya mengenali receiver bernama `kunjungan`). Antrian perawat/kasir/apotek membaca ISI lewat `kondisi_T/K/O` di modul yang sama, bukan label — **jangan menulis saringan antrian sendiri**. Perawat juga menampilkan label `KONSULTASI` (daftar itu satu-satunya pintu ke form upsell; Ruling 10). Satu pasien boleh tampil di dua meja; halaman tagihan basi ditahan lewat sidik item (409). Pemeriksa: `cek_status_kunjungan` (`--hari N`). ⚠ **Batalkan tindakan** (Ruling 12): tindakan PENDING yang belum dibayar ditolak pasien → `TreatmentService.batalkan_tindakan` (tombol di halaman perawat, alasan wajib) — pengembalian kuota/series lewat `_batal_tindakan.py`, SATU aturan dengan Batal kunjungan; tindakan `BATAL` tak pernah dikembalikan lagi. Yang sudah dibayar → tahap 4 (di bawah). ⚠ **Lingkup void tindakan = `kunjungan_tindakan.id_transaksi`** (Ruling 13), juga untuk transaksi TUNGGAL; baris lama tanpa penanda → snapshot `transaksi_detail_tindakan`. Kuota, pagar "tindakan sudah selesai", dan pembatalan series ikut lingkup itu — void konsul tidak menyentuh tindakan yang belum ditagihnya. **Tahap 2 (tindakan prabayar), 2026-10-25, dev; belum di mini PC:** "bisa ditagih" = tindakan **bukan BATAL** tanpa `id_transaksi` (satu definisi, `kondisi_K` + `get_tagihan`) — bayar boleh sebelum tindakan dikerjakan, dengan kotak kuning + centang wajib "dibayar di muka" (server menolak 400 tanpa centang, API v1 juga). ⚠ **Komisi tindakan = dibayar DAN selesai, mana yang terakhir** (`KomisiService.catat_komisi_tindakan`, dipanggil dari bayar DAN `end_tindakan`) — penulis komisi BARU untuk tindakan jangan menebak dari salah satunya. **Void transaksi prabayar MELEPAS tindakan yang belum dikerjakan** (`id_transaksi` → NULL, kuota TIDAK dikembalikan, series TIDAK dibatalkan; `Batalkan` yang mengembalikan, sekali) di KEDUA jalur void; tindakan SELESAI tetap memblok void. Nota menulis "dibayar di muka" dari WAKTU (selesai sesudah `waktu_bayar`), bukan status saat cetak; SELESAI tanpa `waktu_selesai` = data lama, tidak ditandai. **Tahap 4 (hak pasien + uang kembali per tindakan), 2026-10-28, dev (cloud); belum di mini PC:** tindakan PENDING yang SUDAH dibayar lalu ditolak → "Simpan sebagai hak" (`TreatmentService.simpan_sebagai_hak`; bentuk mengikuti CARA dibayar: harga → hak PRABAYAR 6 bulan dari tanggal BAYAR, kuota → kuota kembali, sesi series → sesi kembali PENDING; sesi 1 paket TIDAK membatalkan series-nya) atau "Kembalikan uang" (`KasirService.refund_tindakan`, `jenis_refund='TINDAKAN'`, pola T32 utuh: header tak disentuh, PIN hanya hari lampau). ⚠ **Aturan hak = SATU modul `_hak_prabayar.py`** (`adalah_hak`, `berlaku`, `nilai`, `sesi1_pernah_lunas`, `daftar_belum_dipakai`) — `_compute_charge`, Pakai Sesi, refund, daftar Finance, dan `_batal_tindakan` memakainya; jangan menulis definisi "hak berlaku"/"sesi 1 lunas" kedua. ⚠ **Hak & refund TIDAK mengosongkan `kunjungan_tindakan.id_transaksi`** — `BATAL` + `id_transaksi` = "dibatalkan SESUDAH dibayar"; pagar void T4-4 dan pemeriksa `cek_tindakan_lunas_batal` bergantung pada pasangan itu. Hak PRABAYAR ber-`id_kunjungan_pembuat` NULL (supaya `_series` tak membacanya sebagai sesi 1 series dokter). Refund ditambatkan ke tindakan PEMBAYAR, juga untuk hak. Daftar "Hak Tindakan" (menu kasir) untuk Finance. **Tahap 1+2+4 deploy BERSAMA**, sesudah uji layar U53–U62 + U73–U83. `DESAIN_BAYAR_DULU_BERCABANG.md` · `RENCANA_BAYAR_DULU_TAHAP4.md` |
| **Hak & persetujuan tidak dikunci, barang & uang dikunci** | Proyek memakai `with_for_update()` untuk stok dan pembayaran (plus kunci idempotensi), tapi **tidak** untuk kuota membership, sesi series, maupun approve retur/opname. Akibat terbukti: **dua tindakan Rp 0 dari satu hak sesi**. **SEMUA SUDAH DIKUNCI 2026-10-04**: kuota membership, sesi series, approve+reject opname, approve retur. Dulu dua approve bersamaan lolos pagar `status != DRAFT` dan di opname menghasilkan **dua lot** sementara cache menulis angka satu-approve — buku dan cache berselisih diam-diam. **Pertanyaan yang harus ditanyakan saat menulis pagar status: apa yang terjadi kalau dua permintaan membacanya bersamaan?** — `AUDIT_ALUR_UANG_2026-10-04.md` Temuan 19–20 |

**Sebelum memakai ulang fungsi simpan mana pun: periksa siapa yang commit.**
**Sebelum memakai ulang himpunan role: periksa apakah artinya sama.**

### 4.2 Tailwind dikompilasi lebih dulu — kegagalan SENYAP

Kelas yang tidak dipakai template mana pun **tidak ada** di `static/css/app.css`.
Elemen tetap dirender, hanya tampilannya salah — tombol dengan latar hilang jadi
teks putih di atas putih, tak terlihat.

```bash
python -m scripts.cek_kelas_tailwind nama_template.html
bash deployment/build_tailwind.sh          # kompilasi ulang
```

✅ **Hanya ada SATU app.css sekarang: `sehati_clinic/static/css/app.css`.**
Dulu ada salinan kembar di `app/web/static/` yang tidak dilayani dan tidak ikut
di-build; dokumen ini dan `cek_kelas_tailwind.py` sama-sama menunjuk ke sana.
Asalnya `deployment/setup_self_host.sh`, yang mengunduh ke `app/web/static/` lalu
menambal template agar memuat dari `/static/` — dua tempat berbeda. Kembarnya
**dihapus** dan skripnya diperbaiki (2026-10-04, keputusan dr. Hansen).

✅ **Dikompilasi ulang 2026-10-04.** 467 → 526 kelas; kelas warna hilang **48 → 0**,
diverifikasi pada 37 halaman **terender** (bukan template), tempat kelas dinamis
sudah jadi nilai sebenarnya.

⚠ `dashboard.html` merakit kelas saat render (`bg-{{ st.color }}-50/30`). Scanner
Tailwind tidak bisa melihatnya — `bg-blue-50/30` dan `bg-teal-50/30` memang hilang
sampai didaftarkan di `safelist` pada `tailwind.config.js`. **Kalau menambah warna
di `dashboard_service.py`, daftarkan juga di safelist**, atau kartunya kehilangan
warna tanpa error apa pun.

### 4.3 Audit ditulis di SESI YANG SAMA dengan bisnis

✅ **DIPERBAIKI 2026-10-05** (keputusan dr. Hansen: *aksi tetap jalan, kegagalan audit
juga tercatat*). `log()` kini menulis di dalam SAVEPOINT dan memotong setiap teks ke
lebar kolomnya; kalau tetap gagal, ditulis baris pengganti `AUDIT_GAGAL`. Uraian di
bawah adalah keadaan SEBELUMNYA — disimpan karena pelajarannya berlaku untuk helper
lain yang memakai sesi bersama.

`AuditService.log()` menelan semua exception — docstring-nya berkata *"audit failure
tidak boleh block business"*. **Itu tidak berlaku.** Ia memakai sesi yang sama, jadi
`flush()` yang gagal menandai sesi perlu rollback dan `commit()` milik caller gagal
dengan `PendingRollbackError` — pesan yang tidak menyebut audit sama sekali.

Terbukti 2026-10-04: **User-Agent 314 karakter** (kolom `varchar(255)`, tanpa
pemotongan) membuat pembuatan produk GAGAL. `@@sql_mode` memuat `STRICT_TRANS_TABLES`
dan mini PC memakai image MySQL yang sama — MySQL **menolak**, bukan memotong.

Jadi sebelum menambah field ke audit: **potong ke lebar kolomnya**. Dan kalau menulis
helper yang menelan exception di sesi bersama, ingat bahwa menelan tidak membuat
kegagalannya hilang — ia hanya memindahkan kemunculannya ke tempat yang membingungkan.
`AUDIT_ALUR_UANG_2026-10-04.md` Temuan 23–24.

### 4.4 `.env` tidak masuk `os.environ`

`pydantic-settings` membaca `.env` hanya untuk field yang dideklarasikan di
`Settings`. `os.getenv("APA_PUN")` **kosong di dev** padahal berhasil di mini PC
(Docker `env_file` mengisi environ container). Pakai pola `envval()` di
`clinical_export_batch.py` kalau butuh setelan di luar `Settings`.

### 4.5 Nama anggota enum ≠ nilai kolom

`GenderEnum.LAKI_LAKI = "L"`. Menulis `'PRIA'` ditolak MySQL dengan
`Data truncated` — pesan yang tidak menyebut sebabnya sama sekali.
Kolom VARCHAR lebih buruk: nilai ngawur **diterima diam-diam** dan baru bikin
laporan aneh berbulan-bulan kemudian (`status_transaksi` hanya `BAYAR`/`VOID`).

### 4.6 HTMX

Panel dinamis = **render ulang dari server**, bukan akumulasi di klien. CSS dikirim
di dalam fragmen. Fragmen "tambah kartu" wajib `Cache-Control: no-store`. Identitas
kartu lewat query param, bukan body. Rincian: `sehati-htmx-ui-gotcha` (memori) dan
`DESAIN_MODUL_RACIKAN.md`.

---

## 5. Pemeriksa — jalankan sebelum bilang "selesai"

Semua dari `sehati_clinic/`, kecuali yang pertama dari akar repo.

| Perintah | Menjaga apa |
|---|---|
| `bash scripts/cek_phi_tracked.sh` | Tidak ada berkas PHI/kunci yang dilacak git |
| `python -m scripts.cek_nik` | NIK kosong = NULL; gerbang AST jalur tulis NIK |
| `python -m scripts.cek_gabung_pasien` | 13 tabel penggabungan vs `information_schema` |
| `python -m scripts.cek_clinical_pack` | Paket klinis tidak memuat identitas; pid stabil |
| `python -m scripts.cek_paket_klinis_keluar` | **Mendekripsi paket yang BENAR-BENAR keluar** dan mengauditnya |
| `python -m scripts.cek_top_diagnosa` | Angka laporan kasus terbanyak |
| `python -m scripts.cek_finance_pack` | `medical_soap_raw` tidak ikut paket finance |
| `python -m scripts.cek_serah_tanpa_lot` | Obat `DISERAHKAN` yang lotnya tidak pernah keluar (Temuan 30) |
| `python -m scripts.cek_status_kunjungan [--tanggal YYYY-MM-DD]` | Label `status_antrian` vs `status_seharusnya` (isi kunjungan). HANYA membaca; exit 1 bila ada selisih. **Jalankan di mini PC sebelum & sesudah deploy bayar-dulu** — baris lama berlabel basi tak punya jalan keluar sendiri |
| `python -m scripts.cek_tindakan_lunas_batal` | Setiap tindakan BATAL sesudah dibayar punya TEPAT satu jalur: hak (rencana PRABAYAR / kuota / sesi kembali) dan/atau refund TINDAKAN; arah balik: refund/hak menunjuk tindakan BATAL yang dibayar transaksi itu. HANYA membaca; exit 1 bila ada temuan. Bayar dulu tahap 4 |
| `python -m scripts.cek_smoke_web` | Membuka ~1291 halaman web yang bisa diklik; cari error **dan** tautan ber-segmen kosong (`None`). **Butuh `TEST_USERNAME`/`TEST_PASSWORD`** |
| `python -m scripts.cek_soap_basi` · `cek_tunda_item` · `cek_laporan_racikan` · `cek_tebus_resep` | Modul masing-masing |
| `python scripts/cek_kelas_tailwind.py` | Kelas Tailwind yang tidak ada di app.css |
| `python -m scripts.jejak_uji_ui --mulai` lalu `python -m scripts.jejak_uji_ui` | **Bukti DB untuk uji UI** — apa yang berubah sejak titik awal + invarian uang (header utuh, pembayaran = tagihan, refund hari lampau disetujui orang lain, satu laci per tanggal, laporan omzet = rekap = ekspor = KPI, komisi/membership atas VOID, cache = lot). HANYA membaca. Laporan ke `uji_ui_log/` (diabaikan git). Daftar ujinya: `Project_Memory/UJI_UI_AUDIT_2026-10-05.md` |

**Menulis pemeriksa baru: uji DUA ARAH.** Lulus pada kode benar, **dan gagal** saat
jalur pintas palsu disisipkan. Pemeriksa yang tidak pernah dibuktikan bisa gagal
tidak membuktikan apa pun.

⚠ Beberapa pemeriksa **menulis ke DB** (membuat pasien uji, bahkan menggabungkannya).
Semuanya menolak jalan kalau nama DB bukan `dev`/`test` dan pasiennya banyak.
Jangan lepaskan pagar itu.

---

## 6. Privasi — ini klinik, bukan aplikasi biasa

- **Gerbang PHI pra-commit** = symlink `.git/hooks/pre-commit → scripts/cek_phi_tracked.sh`.
  ⚠ `.git/hooks/` **tidak ikut git**. Setelah kloning baru, pasang lagi — **DUA
  langkah, bukan satu**:
  ```bash
  ln -sf ../../scripts/cek_phi_tracked.sh .git/hooks/pre-commit
  chmod +x scripts/cek_phi_tracked.sh
  ```
  **Kenapa `chmod` ikut:** skripnya ter-commit dengan mode `100644`. Git **melewati hook
  yang tidak executable** — ia mencetak satu baris *hint*, tapi **commit-nya tetap
  jalan**. Jadi gerbangnya terpasang, path-nya benar, isinya benar, dan tidak menahan
  apa pun. Terbukti dua arah 2026-10-04: dengan `644` berkas `data_pasien.csv` berisi
  kolom `nama_pasien,nomor_ktp` lolos commit; dengan `755` ditolak.
  Verifikasi, jangan diasumsikan — harus ada `x`:
  `ls -l scripts/cek_phi_tracked.sh` → `-rwxrwxr-x`.
  ⚠ Mode `100644` itu ada **di repo**, jadi setiap klon memasang gerbang mati dengan
  cara yang sama. **Periksa di desktop dan mini PC.**
- Riwayat git pernah memuat PHI dan **sudah dibersihkan** (2026-09-27), diikuti rotasi
  password. Jangan pernah mengulang: dump SQL, folder `exports/`, `.age`, `.key`,
  `.env` tidak pernah masuk repo.
- **Paket klinis PSEUDONIM, BUKAN ANONIM.** Jangan pernah menyebutnya anonim. Teks
  bebas dikirim apa adanya dan bisa memuat nama orang di dalam kalimat.
- `pasien_pseudonim` adalah **tabel paling sensitif di sistem** — satu-satunya yang
  menyambungkan riwayat klinis di paket ekspor ke orang sungguhan.
- Backup terenkripsi `age`; kunci privat `~/sehati-backup.key` **di desktop**, bukan
  di mini PC. Cron harian 23:59 WIB.

---

## 7. Keputusan dr. Hansen yang mengikat

- **Penggabungan pasien SATU ARAH, tanpa undo.** Jaring pengamannya **catatan kertas**
  (id pasien, id transaksi, nomor nota). Karena itu layar pratinjau **wajib**
  menampilkan angka-angka itu sebelum tombol ditekan — kalau dipangkas, SOP kertasnya
  mustahil dijalankan.
- **Void hanya untuk tindakan yang belum selesai dikerjakan.**
- **Tidak boleh ada tagihan kosong** — menunda seluruh item dipagar, disarankan void.
- **Teks bebas klinis dikirim apa adanya** ke paket analisis; paketnya yang dijaga
  rahasia, bukan isinya yang disensor.
- **Sehati tidak menganalisa.** Ia menyediakan data mentah; analisis di `data_analyst`
  lalu Council AI (proyek Python terpisah).
- **Sebagian hal SENGAJA offline** (SOP kertas), bukan celah yang terlewat — baca
  memori `sehati-sop-offline` / dokumen terkait sebelum mengusulkan otomatisasi.

---

## 8. Keadaan per 1 Oktober 2026

▶ **MULAI DI SINI (2026-12-24):** `Project_Memory/HANDOFF_2026-12-24.md` — Mini PC sudah punya **528 pasien asli** (S3 least-privilege DB + S2 `pip-audit` cron sudah LIVE); `main` & GitHub tersinkron (Tahap 1+2+4 + keamanan Gelombang 2 + `healthcheck` + path `/mnt/d/Ex-Drive-E`); `.venv` sudah di-rebuild. Uji layar Tahap 4 (`U77–U83`) & blokir Admin SOAP ditunda — **jangan deploy ke Mini PC sebelum uji layar disetujui**.

*(Handoff sebelumnya: `Project_Memory/HANDOFF_2026-10-28.md` & `HANDOFF_2026-10-25.md`.)*

**Sudah jalan di klinik:** pendaftaran · antrian · SOAP + diagnosa terkode (ICD-10 &
estetik internal) · tindakan · resep & racikan · apotek (termasuk tebus resep luar &
penundaan sebagian) · kasir · membership · komisi · laporan · ekspor Finance
(file-drop harian) · backup terenkripsi terjadwal.

**Migrasi terakhir (dev):** `20261021_0100` — bayar dulu tahap 1: `kunjungan_tindakan.id_transaksi` (tindakan "tahu" transaksi yang menagihnya) + status tindakan `BATAL`/`PRABAYAR` + `transaksi_refund.id_kunjungan_tindakan`, plus backfill tindakan lama. Migrasi hanya menambah; berhenti sendiri bila ada tindakan lunas yang tak bisa dipetakan. **BELUM di mini PC** — jalankan `cek_status_kunjungan` di sana sebelum & sesudah deploy. Sebelumnya `20261016_0200` — migrasi DATA: baris uang keluar (refund jenis VOID)
untuk void hari lampau lama (K4-1). Sebelumnya `20261016_0100` — `kasir_closing.tanggal_sesi` + indeks
UNIK, satu sesi laci per tanggal (Audit T4-6). Sebelumnya `20261013_0100` — `kunjungan_resep.id_transaksi` + backfill
(Audit T2-2). **Ketiganya DI MINI PC sejak 2026-10-21 08:12** (deploy `main` per `431800c`,
backup `sehati_db_20261021_080857` tepat sebelumnya; mini PC saat itu: 0 sesi kasir, 0 void,
1 transaksi → migrasi data mengisi 0 baris). ⚠ Deploy ini **TANPA uji layar U53–U62** atas
keputusan dr. Hansen 2026-10-21 (pengecualian aturan §1.1) — uji layar menyusul di mini PC.
Sebelumnya `20261007_0100` — kolom `pasien.no_rm_omnicare` + unique index
(Sehati jadi sumber No. RM Omnicare selama input ganda; `DESAIN_NO_RM_OMNICARE.md`).
**Di mini PC sejak 2026-10-07 09:41** (backup `sehati_db_20261007_094058`). Sebelumnya `20261006_0100` (tabel `retur_pasien` + `retur_pasien_lot` + jenis mutasi
`RETUR_PASIEN`), sebelumnya `20261005_0100` (penyetuju refund + pemulihan header, T32) —
**keduanya sudah di mini PC** (deploy 2026-10-05 22:50, sesudah klinik tutup; backup
`sehati_db_20261005_224934` dibuat tepat sebelumnya). Mini PC & dev: `20261006_0100`,
60 tabel. Saat deploy mini PC punya **0 transaksi** (33 pasien) — pemulihan header T32
tidak mengubah satu angka pun. ⚠ `data_analyst` tetap perlu tahu kontrak KE DEPAN:
`transactions_raw.total_tagihan` bruto, refund dikurangi terpisah menurut `tgl_refund`.

⚠ **DATA SAAT INI = TRIAL RUN — ABAIKAN** (keputusan dr. Hansen 2026-10-07). Isi DB mini
PC maupun DB dev saat ini masih uji coba, BUKAN data klinik yang harus dirapikan:
- 33 pasien di mini PC yang belum punya No. RM Omnicare — **jangan diusulkan diisi/dibereskan**;
- komisi AKTIF atas transaksi VOID (#5 di dev, Rp 4.712) — **jangan diusulkan dibersihkan**;
- transaksi mini PC 2026-10-05 22:54 (sesudah deploy) — **tidak perlu ditanyakan lagi**;
- angka laporan/omzet dari data ini tidak bermakna bisnis.
Jangan memasukkan hal-hal di atas ke daftar "menunggu keputusan". Yang tetap berlaku: kode,
migrasi, dan pagar-pagarnya — keputusan ini tentang DATA, bukan tentang perbaikan kode.
Tanyakan ulang saat klinik mulai memakai data sungguhan (gerbang keamanan §8 di bawah).

✅ **Kerja 4–5 Oktober SUDAH di `main`** (2026-10-05, atas permintaan dr. Hansen):
`main` dimajukan fast-forward `304b58c` → `55eeaea` (46 commit, satu rantai lurus;
semua cabang `laptop/…` adalah leluhurnya). Remote `core` (`sehat-i-core`) repo LAIN —
tidak disentuh. Mini PC = `main` per `431800c` (deploy 2026-10-21 08:12 — audit mendalam tahap 2–4,
migrasi s/d `20261016_0200`). Sebelumnya `9507426` (2026-10-07 09:41 — No. RM Omnicare + tombol
cabang, migrasi `20261007_0100`). Sebelumnya `2bb0751` (09:00, laporan apotek).
Peta kerja 4 Okt: `Project_Memory/RINGKASAN_KERJA_2026-10-04.md`.

**Baru selesai (2026-10-04, dari laptop):** kompilasi ulang Tailwind (48→0 kelas warna
hilang) · paket klinis Tahap B · verifikasi S1 CSP/HSTS · **F3 snapshot line-item
Finance** (`transaksi_detail_tindakan` akhirnya ditulis) · workspace laptop + gerbang PHI.

**Baru selesai (Sep 30 – Okt 1):** normalisasi NIK · penggabungan pasien sungguhan ·
paket klinis ber-pseudonim Tahap A · laporan Kasus Terbanyak · `age` di image
container + folder drop klinis.

✅ **Suite test: 166 lulus** (2026-10-05, desktop; +10 T32, +6 T28, +5 T27, +19 retur pasien). 3 test lama gagal di DB dev KARENA uji UI hari itu (mengharapkan SEED-003 masih antre — test bergantung data seed) dengan kredensial uji terpasang — hijau penuh. Yang dilewati: `test_full_login_flow`, karena fixture lokalnya menanam sandi `password123` — alur login→/me→logout belum pernah teruji sungguhan. Dua cacat 500 dan temuan `created_at` semuanya sudah diperbaiki.
⚠ **Tanpa `TEST_USERNAME`/`TEST_PASSWORD` yang sah, 31 test DILEWATI — seluruh lapisan
endpoint HTTP (pasien, kunjungan, dokter, antropometri, auth).** Ringkasan pytest
menampilkan "dilewati" dengan warna yang sama seperti lulus, sehingga laporan lama
"96/108 lulus, 0 gagal" sesungguhnya **belum pernah menjalankan route sekali pun**.
Dua cacat 500 ketemu begitu dijalankan — `Project_Memory/UJI_PENUH_LAPTOP_2026-10-04.md`. Enam test
sempat merah: lima fixture usang dari dunia pra-#54 (menyetel `COMPLETED` sebagai bukti
serah obat, padahal #54 menggantinya dengan bukti per-item), satu artefak skema laptop.

⚠ **Kalau DB dibangun dengan `create_all()` dan bukan migrasi, ia KEHILANGAN indeks
UNIQUE** — laptop menerima data yang produksi tolak. Lihat `ALUR_DUA_MESIN.md` §7 dan
`AUDIT_ALUR_UANG_2026-10-04.md` Temuan 18.

```bash
docker compose ... exec -T sehati-app python -m pytest tests/integration/ tests/unit/ -q
```

**Menunggu dikerjakan:**

| Apa | Catatan |
|---|---|
| ~~Paket klinis **Tahap B**~~ | **KODE SELESAI 2026-10-04** — 5 berkas (tindakan, resep, racikan, racikan_bahan, followup), tanpa migrasi. Pagar baru `KOLOM_UANG`. ⚠ **Belum diuji ujung-ke-ujung**: ZIP+enkripsi age butuh `BACKUP_RECIPIENT` yang hanya ada di desktop. `Project_Memory/DESAIN_CLINICAL_PACK_TAHAP_B.md` |
| Combo obat (AB Reguler/Premium) | butuh migrasi · `DESAIN_APOTEK_BATCH_DAN_COMBO.md` |
| Konversi batch (SR/SR2/SRO) | butuh migrasi · dokumen yang sama |
| S1 — CSP + HSTS | **Sebagian besar SUDAH ADA** (commit `adb0459`): CSP aktif & menegakkan. **HSTS SUDAH AKTIF di mini PC** — `max-age=31536000` (1 tahun, bukan 1 hari seperti saran §3; diverifikasi lewat header 2026-10-05, siapa/kapan menyalakannya tak tercatat). Sisa: hapus `'unsafe-inline'` (89 handler inline + 275 atribut style). `Project_Memory/S1_CSP_HSTS.md` |
| ~~Kompilasi ulang Tailwind~~ | **SELESAI 2026-10-04** — 48 → 0 kelas warna hilang. §4.2 |
| NIK mentah di `audit_log` | `nonaktifkan()` & `gabungkan()` menulisnya mentah, padahal aturan proyek melarang. **Belum diubah — menunggu keputusan dr. Hansen**, bisa jadi disengaja untuk ketertelusuran. |
| **Finance: T33 + T34** — DITUNDA (dr. Hansen 2026-10-05) | `doc_number` (nomor jurnal) tidak pernah diisi untuk transaksi sejak 6 Juli 2026; `doc_number_refund` tak pernah diisi sama sekali. Urutan WAJIB: **T34 dulu** — pisahkan `except IntegrityError` di `proses_bayar` per nama constraint, karena begitu `doc_number` mulai diisi, pesan "pembayaran sudah diproses" bisa berbohong — lalu isi `doc_number` saat INSERT (`TRX-YYYY-MM-` + LPAD `id_transaksi`, turunan PK, bukan COUNT/MAX), backfill di mini PC, dan tambah pemeriksa "kolom yang diekspor benar-benar terisi". Tanpa migrasi. `AUDIT_ALUR_UANG_2026-10-04.md` Temuan 33–34 |
| ~~Mini PC — query deteksi~~ | **DIJALANKAN 2026-10-05: bersih** — mini PC belum punya transaksi sama sekali, jadi Temuan 3/5/11 & membership-pasien-lain kosong. `APP_ENV=production`, `APP_DEBUG=false`. ✅ **Penyetuju PIN** (2026-10-07, diverifikasi di mini PC): Admin kini ber-PIN → 2 akun penyetuju (1 Superadmin + 1 Admin). ⚠ PIN Admin saat ini **hanya diketahui dr. Hansen**. Pagar "penyetuju ≠ pemroses" membandingkan AKUN (`id_staf`), bukan orang — jadi selama itu, dr. Hansen bisa memproses sebagai Superadmin dan menyetujui sebagai Admin, dan audit mencatat "disetujui Admin". Wajar selama trial run; tanyakan ulang saat PIN Admin diserahkan ke orang lain. |
| Kecil | **Nominal Top produk = qty × harga MASTER hari ini**, bukan harga yang ditagih — harga naik, nominal bulan lalu ikut naik (pola pra-T27; `_rakit_item_produk`) · **`test_booking_service` tidak membersihkan datanya** — tiap run suite membuat 2 pasien `BKT-…` + kunjungan ANTRI hari ini di DB dev, dan itu MEMBLOKIR tutup kasir hari itu (terbukti 2026-10-05: 6 run → 12 kunjungan, uji U12 terhenti; dibereskan manual jadi BATAL) · `test_full_login_flow` menanam sandi `password123` (alur login→/me→logout tak pernah teruji) · tiga pemeriksa penulis-DB (`cek_gabung_pasien`, `cek_clinical_pack`, `cek_top_diagnosa`) belum dijalankan di desktop |

**⚠ Pengerasan keamanan (#33–36, S1–S8) adalah GERBANG, bukan antrean.** Ia harus
selesai **sebelum data pasien asli masuk**, bukan dikerjakan berurutan kapan sempat.
Per 1 Oktober 2026 belum ada tanggal untuk itu — tanyakan kalau mendekat.

---

## 9. Mau tahu lebih dalam

`Project_Memory/` — 80 dokumen. Yang paling sering dibutuhkan:

| Berkas | Kapan dibaca |
|---|---|
| **`RINGKASAN_KERJA_2026-10-04.md`** | **Pintu masuk kerja 4 Okt: keadaan cabang, buku besar 30 temuan, 3 query yang harus dijalankan di mini PC, antrean keputusan** |
| `01_project_overview.md` · `02_architecture.md` | Orientasi awal |
| `03_database_schema.md` | Sebelum menyentuh skema |
| `05_coding_style.md` · `04_api_rules.md` | Sebelum menulis kode/route baru |
| `06_business_logic.md` | Aturan bisnis (harga, komisi, membership) |
| `07_known_issues.md` · `BACKLOG_KONSOLIDASI_2026-09-30.md` | Apa yang sudah diketahui rusak/tertunda |
| `11_decisions_log.md` | Kenapa sesuatu dibuat begitu |
| `DESAIN_*.md` | Rancangan per modul — **baca sebelum mengubah modul itu** |
| `12_smoke_test_guide.md` | Sebelum & sesudah deploy |
| `ALUR_DUA_MESIN.md` | **Kerja di laptop**, sinkron desktop⇄laptop, aturan deploy |
| `S1_CSP_HSTS.md` | Sebelum menyentuh header keamanan atau CSP |
| `DESAIN_CLINICAL_PACK_TAHAP_B.md` | Sebelum menyentuh ekspor paket klinis |
| `DEAD_CODE_SWEEP_2026-10-04.md` | Sebelum menghapus fungsi yang "kelihatan tidak dipakai" |
| `AUDIT_ALUR_UANG_2026-10-04.md` | **Sebelum menyentuh void/laporan apotek** — ada temuan terbuka |
| `UJI_PENUH_LAPTOP_2026-10-04.md` | **Sebelum percaya "suite hijau"** — apa yang tidak teruji di laptop & kenapa |

⚠ `00_README.md` dan `10_ai_collaboration_guide.md` ditulis Juni 2026 untuk skema
multi-AI review yang sudah tidak dipakai. Masih berguna sebagai indeks, tapi
**dokumen ini (CLAUDE.md) yang berlaku** kalau keduanya berbeda.

---

## 10. Gaya kerja yang terbukti cocok

- **Rancang dulu untuk modul besar**, tunjukkan ke dr. Hansen, baru bangun.
- **Sederhana mengalahkan pintar.** Kutipan beliau setelah panel HTMX berhasil di
  iterasi kelima: *"sometimes simplicity is the answer"*. Kalau sebuah UI butuh banyak
  sinkronisasi state di klien, ganti jadi render ulang dari server.
- **Tulis alasannya di kode, bukan hanya apanya.** Komentar di repo ini sengaja
  menjelaskan *kenapa begini dan apa yang rusak kalau diubah* — itu yang menyelamatkan
  sesi berikutnya. Pertahankan kebiasaan itu.
- **Pesan commit panjang dan jujur**, termasuk kesalahan sendiri dan temuan yang belum
  dikerjakan. Riwayat git di sini adalah dokumentasi, bukan catatan administratif.
