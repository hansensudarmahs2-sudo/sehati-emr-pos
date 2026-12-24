# Uji UI — semua perbaikan audit alur uang (cabang `laptop/audit-alur-uang-putaran-21`)

Untuk dr. Hansen, di **desktop** (http://localhost:8001), SEBELUM deploy ke mini PC
(CLAUDE.md §1.1). Setiap butir punya **bukti di DB** lewat `scripts/jejak_uji_ui.py`.

## Cara mencatat — dua perintah per kelompok

⚠ **Harus di WSL, bukan PowerShell.** Di PowerShell, `python` adalah Python Windows yang
tidak mengenal proyek ini ("No module named scripts.jejak_uji_ui"). Dan di WSL perintahnya
`python3`.

Sekali per jendela terminal:

```bash
wsl
cd /mnt/d/Ex-Drive-E/Claude/Projects/sehati-emr-pos/sehati_clinic
source .venv/bin/activate
```

Lalu, untuk setiap kelompok uji:

```bash
python3 -m scripts.jejak_uji_ui --mulai      # 1. SEBELUM menguji
python3 -m scripts.jejak_uji_ui              # 2. SESUDAHNYA — laporan + [OK]/[GAGAL]
```

Atau langsung dari PowerShell tanpa masuk WSL (satu baris):

```bash
wsl -e bash -lc "cd /mnt/d/Ex-Drive-E/Claude/Projects/sehati-emr-pos/sehati_clinic && source .venv/bin/activate && python3 -m scripts.jejak_uji_ui"
```

Laporan tersimpan di `sehati_clinic/uji_ui_log/jejak_<waktu>.md` (diabaikan git), bisa
dibuka dari Windows di `D:\Ex-Drive-E\Claude\Projects\sehati-emr-pos\sehati_clinic\uji_ui_log\`.
Isi kolom **Hasil** di tabel bawah dengan ✅ / ❌ + catatan singkat, lalu commit dokumen ini.
Kolom **Jejak §** menunjuk bagian laporan yang membuktikan butir itu.

⚠ **Keadaan awal DB dev (2026-10-05):** jejak §6 sudah ❌ — 3 komisi AKTIF (Rp 4.712)
atas transaksi #5 yang di-VOID 21 Sep lewat `force_past_day_void` SEBELUM diperbaiki.
Itu bukan akibat uji Anda; itu bukti Temuan 3/11 nyata di data, dan kemungkinan ada juga
di mini PC. Jangan dibersihkan sebelum diputuskan (menyentuh uang staf).

## Persiapan

| | |
|---|---|
| Akun | `hansen` (Superadmin, ber-PIN) · `kasir` · `admin` · (`petugas_fo` tidak dipakai di kelompok A — FO tidak berhak membayar) |
| PIN kedua | **Setel PIN untuk `admin`** (menu Staf). Refund hari lampau butuh penyetuju ≠ pemroses; di dev hanya `hansen` yang ber-PIN |
| Pasien uji | `SEED-001/002/003` (SEED-003 sudah ANTRI_BAYAR hari ini) — jangan pakai pasien sungguhan |
| Obat tertunda | 20 item hari lampau sudah ada di **Obat Tertunda** |

---

## A. Kasir & uang — paling penting

| ID | Temuan | Langkah di UI | Yang harus terlihat | Jejak § | Hasil |
|---|---|---|---|---|---|
| U01 | T28 | Login `kasir` → **Tutup Kasir** → Buka Kasir, modal Rp 200.000 | Laci terbuka; keterangan "Laci tanggal …" | 4 | |
| U02 | T28 | Login `hansen` (Superadmin) atau `admin` — **bukan** yang membuka laci — → bayar tagihan SEED-003. (FO **tidak** berhak membayar: menu kasir hanya Kasir/Admin/Owner/Superadmin — koreksi 2026-10-05) | — | 2 | |
| U03 | T28 | Kembali sebagai `kasir` → **Tutup Kasir** (jangan tutup dulu) | Pembayaran oleh `hansen`/`admin` **ikut** di expected; tabel **Rincian per petugas** memuat namanya | 4, 5 | |
| U04 | T28 | Sebagai `admin` coba **Buka Kasir** | **Ditolak**: "Laci masih terbuka: sesi #… tanggal …" | 4 | |
| U05 | T32 | **Obat Tertunda** → pilih satu item → isi alasan → **✗ Batal** TANPA PIN | **Ditolak**: "…butuh persetujuan PIN Admin/Superadmin/Owner" | 3 | |
| U06 | T32 | Ulangi, pilih penyetuju `hansen`, PIN **salah** | Ditolak "PIN penyetuju salah…" | 1, 3 | |
| U07 | T32 | Login `hansen`, proses refund dan pilih **diri sendiri** sebagai penyetuju | `hansen` **tidak ada** di daftar penyetuju (disaring) | — | |
| U08 | T32 | Sebagai `kasir`: penyetuju `hansen` + PIN benar | Berhasil "…dibukukan hari ini" | 3 | |
| U09 | T32 | Catat dulu **Laporan → Omzet** tanggal transaksi asal item itu, lalu sesudah U08 buka lagi | Omzet tanggal **asal TIDAK berubah**; omzet **hari ini** turun sebesar refund ("refund hari ini") | 5 | |
| U10 | T32 | Cetak ulang nota transaksi asal | Baris "↩ Dikembalikan", TOTAL bersih, **kembalian tidak membesar** | — | |
| U11 | T32 | Coba **void** transaksi asal itu | **Ditolak**: "sudah ada 1 refund … uang keluar dua kali" | 1 | |
| U12 | T28 | **Tutup Kasir**: isi counted sesuai expected → Tutup | Selisih 0; slip Z menulis **Dibuka:** kasir, **Ditutup:** (yang menutup) | 4 | |
| U13 | T28 | Sesudah tutup, bayar satu transaksi lagi → buka slip Z sesi tadi | Slip memuat **"! MASUK SESUDAH TUTUP"**; angka tutup **tidak berubah** | 4 | |
| U14 | T28 | Coba **Buka Kasir** lagi hari ini | **Ditolak**: "sudah pernah dibuka dan ditutup" | 4 | |
| U15 | T28 | *(hari lain)* bayar SEBELUM menekan Buka Kasir, lalu buka | Kotak kuning **"pembayaran masuk SEBELUM kasir dibuka"**, tetap dihitung | 4 | |
| U16 | T1 | Transaksi yang obatnya sudah **DISERAHKAN** → coba void | **Ditolak**: "…item SUDAH DISERAHKAN…" | 1 | |
| U17 | T3/T5 | Sebagai `admin`: **force void** transaksi kemarin (yang komisinya ada, tanpa obat diserahkan) | Berhasil; jejak §6 **tidak bertambah** komisi AKTIF atas VOID | 6 | |

## B. Nota (T27)

| ID | Langkah di UI | Yang harus terlihat | Jejak § | Hasil |
|---|---|---|---|---|
| U18 | Bayar kunjungan BARU yang berisi tindakan → cetak nota A5 & thermal | Baris tindakan = harga yang ditagih; **tanpa** tanda "direkonstruksi" | 2 ("punya snapshot tindakan") | |
| U19 | Cetak ulang nota lama berisi tindakan (mis. #24) | Tanda kecil **"Rincian direkonstruksi dari harga saat ini"** | — | |
| U20 | *(perlu pasien bermembership berkuota)* tindakan kuota → nota | Baris **Rp 0** + "↳ Benefit VIP (prabayar) · nilai normal Rp …"; thermal versi pendek; **tidak ada** baris "Benefit Member −Rp" | 2 | |

## C. Apotek

| ID | Temuan | Langkah di UI | Yang harus terlihat | Jejak § | Hasil |
|---|---|---|---|---|---|
| U21 | T29 | Buat lot ber-ED **lewat** (penerimaan/opname dengan ED kemarin) untuk satu obat → buka resep yang memakai obat itu di **Apotek** | Batch FEFO **merah** + "⚠ KEDALUWARSA"; tombol serah tetap bisa | 7 | |
| U22 | T30 | Serahkan obat yang stoknya **kurang**, lalu void transaksinya (hari sama) | Tidak ada lot `VOID-RETURN` baru berisi barang yang tak pernah keluar | 7 | |
| U23 | T20 | **Opname** → approve, **klik dua kali cepat** | Hanya **1** lot/penyesuaian; cache = lot | 1, 7 | |
| U24 | T20 | **Retur** → approve, klik dua kali cepat | Audit approve **1** kali | 1 | |

## D. Klinis & membership (kerja laptop 4 Okt — belum pernah diuji di UI desktop)

| ID | Langkah di UI | Yang harus terlihat | Hasil |
|---|---|---|---|
| U25 | Login dokter → **Dashboard** | Tidak error; daftar tindakan selesai **berisi** | |
| U26 | Pasien SEED-001 → **Timeline antropometri** | Tidak error; grafik berat badan tidak datar | |
| U27 | Tulis SOAP untuk 2–3 kunjungan berbeda di HARI yang sama → **Riwayat** pasien | Muncul **2–3 entri**, bukan luruh jadi satu | |
| U28 | **Pasien → Membership** (pasien bermembership) | Nomor aktivasi tertaut ke nota **pasien yang sama**; tak ada tautan "None" | |
| U29 | **Kasir → Cari Transaksi** | Transaksi membership tidak memunculkan tautan `/None` | |

## E. Tampilan, keamanan, ekspor

| ID | Langkah | Yang harus terlihat | Hasil |
|---|---|---|---|
| U30 | Telusuri Kasir, Apotek, Laporan, Dashboard | Semua tombol/badge **berwarna** (Tailwind dikompilasi ulang 4 Okt) | |
| U31 | Buka DevTools (F12) → Console, pakai halaman di atas | **Tidak ada** pesan "Content Security Policy" | |
| U32 | **Finance Export** hari ini → `daily_operational_summary` | Kolom **`total_refund`**; `total_omzet` = laporan omzet | |
| U33 | **Clinical Export** (Tahap B) | 5 berkas baru ikut; paket terenkripsi (butuh `BACKUP_RECIPIENT` di desktop) | |

## G. Retur dari pasien (modul baru, dibangun 2026-10-05)

Persiapan: transaksi yang obatnya SUDAH diserahkan ≤ 7 hari lalu (mis. #270 SEED-003, Cream CP).

| ID | Langkah di UI | Yang harus terlihat | Jejak § | Hasil |
|---|---|---|---|---|
| U34 | **Kasir → Cari Transaksi** → tombol **↩ Retur** pada transaksi BAYAR | Halaman retur memuat obat yang sudah diserahkan, batas tanggal 7 hari, saran pengganti golongan sama | — | ✅ 05/10 — #270, Cream CP tampil, batas 7 hari, saran golongan |
| U35 | Retur **penuh**, Kembalikan uang, Tunai, centang "kembali ke stok" | Nota retur "PENGEMBALIAN DANA"; omzet HARI INI turun; stok obat naik kembali | 1, 3, 5, 7 | ✅ 05/10 — RPS-2026-10-000416, Rp 150.000 tunai; komisi VOID; cache 100 = lot 100; omzet 4 pembaca sepakat |
| U36 | Retur **sebagian** (qty kurang dari sisa) TANPA PIN | **Ditolak** "Retur SEBAGIAN … butuh persetujuan PIN" | 1 | ✅ 05/10 — dikonfirmasi dr. Hansen di layar: retur sebagian tanpa PIN ditolak (penolakan ini memang tak meninggalkan jejak DB — tidak ada yang disimpan) |
| U37 | Ulangi dengan penyetuju `admin` + PIN | Berhasil; nota bertanda "(sebagian)" | 3 | ✅ 05/10 — RPS-…417 & …418 (Azithromycin, sebagian), penyetuju `admin` |
| U38 | **Tukar** dengan produk LEBIH MAHAL | Nota "PENUKARAN PRODUK" + "Selisih dibayar pasien"; laci (Tutup Kasir) hanya bertambah selisih | 2, 5 | ✅ 05/10 — RPS-…419: pengganti Rp 70.000, selisih Rp 50.000 dibayar; transaksi pengganti #1197 lunas |
| U39 | **Tukar** dengan produk LEBIH MURAH | "Sisa nilai tidak dikembalikan"; laci & omzet TIDAK bergerak | 5 | ✅ 05/10 — RPS-…420: hangus Rp 50.000. Terjadi TANPA peringatan → dr. Hansen minta peringatan → U44. Retur ini atas produk PENGGANTI (#1197): pencarian transaksi asal terbukti benar di pemakaian nyata |
| U40 | Retur alasan **Dugaan alergi** → login dokter peresep → **Draf SOAP** | Kartu draf + kotak kuning alergi; Setujui TANPA memilih keparahan → **ditolak**, tidak ada yang tersimpan | — | ✅ 05/10 — dikonfirmasi dr. Hansen di layar: setujui tanpa keparahan → pesan "Pilih tingkat keparahan alergi dulu"; tidak ada yang tersimpan (jejak: tak ada SOAP_DRAF_DISETUJUI sebelum 12:52:33) |
| U41 | Setujui lagi dengan keparahan dipilih | "Alergi dicatat di data pasien"; data pasien memuat alergen itu; KPI "Total Kunjungan" TIDAK bertambah | — | ✅ 05/10 — dokter menyetujui 12:52:33; SOAP_DRAF_DISETUJUI + ALERGI_DARI_RETUR di detik yang sama; alergi #44 'Clobetasol Propionat 0,05%' dari kandungan |
| U42 | Coba **void** transaksi asal yang sudah diretur | Ditolak (sudah ada refund) | 1 | |
| U43 | Retur obat yang diserahkan > 7 hari lalu | Tidak ada form; "lewat batas 7 hari" | — | 🤖 diuji OTOMATIS (test_lewat_7_hari_ditolak) — keputusan dr. Hansen 05/10: DB dev tak punya serah > 7 hari |
| U44 | **Tukar** dengan pengganti LEBIH MURAH (permintaan dr. Hansen 2026-10-05) | Halaman **konfirmasi**: kotak MERAH "Sisa Rp X TIDAK dikembalikan", centang wajib "Pasien sudah diberi tahu dan setuju"; tanpa centang → ditolak server; lebih mahal → kotak kuning "Terima dari pasien Rp X"; setara → hijau. Belum ada yang tersimpan sebelum "Proses tukar" | 3b | ✅ 05/10 — dicoba dr. Hansen di layar, sesuai |
| U45 | Transaksi yang sudah punya retur/refund (mis. #1323) | **Cari Transaksi**: di bawah total ada "↩ Rp X dikembalikan" (+"termasuk tukar") dan "bersih Rp Y"; tombol ⚡ Force Void hilang. **Halaman tagihan**: kotak kuning "Pengembalian & retur" (tanggal, trx, nomor RPS bertaut ke nota retur, nilai, metode, petugas, penyetuju). **Void**: ditolak dengan pesan yang menyebut nomor RPS + nilainya | — | ✅ 05/10 — dicoba dr. Hansen: kotak tampil, tombol void hilang. Memunculkan 3 temuan tampilan halaman tagihan lunas (status DISERAHKAN tampil PENDING, subtotal Rp 0, header = trx TUKAR) |
| U46 | Halaman tagihan LUNAS: Cari Transaksi → baris **trx #1323** → Detail (kunjungan #1122, asal + tukar); pembanding lunas biasa: **trx #271** → Detail | Status obat yang sudah diambil = **DISERAHKAN** (hijau), bukan PENDING. Header memuat SEMUA transaksi (#1323 Klinis Rp 175.000 · #1324 Tukar retur Rp 30.000), masing-masing tombol A5/Thermal sendiri. Ringkasan per transaksi, baris "↳ dikembalikan/ditukar", lalu **DIBAYAR BERSIH Rp 175.000**. Kunjungan satu transaksi: satu baris + TOTAL TAGIHAN. Halaman BELUM bayar tidak berubah | — | ✅ 05/10 — dicoba dr. Hansen di layar, sesuai (render otomatis: 1122 → bersih Rp 175.000; 73 → Rp 500.000; 228 → Rp 150.000; belum bayar #27 tetap subtotal) |
| U47 | Laporan → **Rekap Apoteker** dan **Top Produk**, tanggal 05/10/2026 | Rekap apoteker: baris Clarolid 5 tetap 5 + "↩ diretur 3 · RPS-…477"; tidak ada angka yang berkurang. Top produk: Clarolid **2 tablet** "bersih · 5 diretur"; Azithromycin hanya menghitung pengganti. CSV keduanya punya kolom `qty_diretur` (rekap: + `nomor_retur`) | — | 🤖 dirender 05/10 (layar + CSV, angka sesuai) — menunggu dicoba di layar |
| U48 | **Cari Pasien** dibuka tanpa mengetik | Langsung tampil baris kuning "No. RM Omnicare tertinggi: JJ-… · JC-…" + 10 pasien terakhir didaftarkan, kolom RM Sehati & RM Omnicare. Ketik lalu hapus kata kunci → kembali ke 10 terbaru | — | ✅ 07/10 — dicoba dr. Hansen di MINI PC, sesuai |
| U49 | **Pasien baru**: tombol Cabang Jemur terpilih dari awal, prefix `JJ-` tertulis; klik Citraland → berubah `JC-`. Ketik angka `08124` (Jemur) | Tersimpan `JJ-8124`; Cari Pasien menunjukkan tertinggi JJ-8124; kotak sukses punya tautan "📋 Data untuk Omnicare". Daftarkan pasien lain dengan `JJ-8124` → ditolak, pesan menyebut pemiliknya. Isi `JX-1` → ditolak "Bentuknya JJ-angka…" | — | ✅ 07/10 — dicoba dr. Hansen di layar desktop & MINI PC, sesuai |
| U50 | **Edit pasien**: pasien bernomor JC- dibuka → tombol Citraland terpilih & angka terisi; ganti angka, simpan; lalu kosongkan angka & simpan | Nomor tampil di detail ("Omnicare JC-…"), lalu hilang setelah dikosongkan | — | ✅ 07/10 — dicoba dr. Hansen di layar desktop & MINI PC, sesuai |
| U51 | **📋 Data untuk Omnicare** (dari detail / Cari Pasien) | Teks besar: RM Omnicare, RM Sehati, nama, JK, tgl lahir (dd-mm-yyyy), NIK LENGKAP, telepon, alamat, email, referensi + kotak "Semua sekaligus" yang bisa diblok. Login sebagai Dokter/Kasir → tombol tidak ada, URL langsung → 403 | — | ✅ 07/10 — dicoba dr. Hansen di layar desktop & MINI PC, sesuai |
| U52 | **Ketik `JJ-8124` dan `jj 08124`** di Cari Pasien | Keduanya menemukan pasien yang sama | — | ✅ 07/10 — dicoba dr. Hansen di layar desktop & MINI PC, sesuai |
| U53 | Audit T1-B: buka detail pasien yang sudah DIGABUNG (dari Audit Pasien → buka rekam) | Pita merah "Pasien ini NONAKTIF — sudah digabung ke …" dengan tautan ke pasien yang bertahan. Pasien VIP yang digabung tidak ada lagi di dropdown New Booking; pasien yang bertahan (bila membership pindah) bisa di-booking | — | 🤖 dirender 13/10 (pita muncul di pasien nonaktif #3, tidak di pasien aktif) |
| U54 | Audit T2-4: kunjungan di ANTRI_BAYAR → menu **Ubah** di antrian FO | Pilihan hanya "Antri Obat" dan "Batal" — **tidak ada "Completed"**. Kunjungan hanya selesai lewat kasir | — | 🤖 diuji otomatis 13/10 |
| U55 | Audit T2-3: buka halaman tagihan kasir, lalu (di tab lain) FO membatalkan kunjungan itu, lalu kasir tekan Bayar | Ditolak: "Kunjungan … sudah DIBATALKAN — tidak bisa dibayar". Tidak ada transaksi terbentuk | — | 🤖 diuji otomatis 13/10 |
| U56 | Audit T2-1: pasien dengan obat → bayar → (obat BELUM diserahkan) dokter Ubah Konsul tambah tindakan → perawat selesai → kasir bayar susulan | Sesudah bayar susulan kunjungan tetap di **antrian apotek**; obat lama bisa diserahkan | — | 🤖 diuji otomatis 13/10 |
| U57 | Audit T2-2: satu kunjungan, bayar obat A → (belum diserahkan) dokter tambah obat B → bayar susulan → **void transaksi kedua** | Hanya obat B batal; obat A tetap di antrian apotek dan bisa diserahkan | — | 🤖 diuji otomatis 13/10 |
| U58 | Audit T2-5: Batal antrian untuk kunjungan yang (a) sudah dibayar, (b) tindakannya sudah selesai | (a) ditolak "…sudah DIBAYAR … Batalkan lewat VOID"; (b) ditolak "…SUDAH SELESAI … Tagih lewat kasir" | — | 🤖 diuji otomatis 13/10 |
| U59 | Audit T2-5: pasien VIP berkuota → dokter tulis SOAP (kuota terpakai) → FO Batal antrian sebelum ditindak | Sisa kuota di halaman Membership kembali seperti sebelum SOAP | — | 🤖 diuji otomatis 13/10 |
| U60 | Audit T2-7/T2-8: Apotek → Tebus Resep pasien dengan resep lama → centang → **klik Simpan dua kali cepat** (atau dua tab) | Hanya SATU kunjungan tebus terbentuk; yang kedua ditolak "…sedang/sudah ditebus…". Lalu di kasir "Sisakan" seluruh item tebus itu → resep lama MUNCUL LAGI di daftar tebus (dulu hilang selamanya) | — | 🤖 diuji otomatis (pagar) 13/10 — route lewat layar belum |
| U72 | Audit K4-2: retur TUKAR obat X → Y; lalu Kasir → Cari Transaksi → transaksi TUKAR → ↩ Retur Y jenis **uang kembali** | Tanpa penyetuju + PIN ditolak ("Uang kembali atas obat PENGGANTI hasil tukar … butuh persetujuan PIN"); dengan PIN orang lain diterima. Retur Y jenis TUKAR lagi tetap tanpa PIN | — | 🤖 diuji otomatis 21/10 — layar belum |
| U62 | Audit K4-1: transaksi KEMARIN (pasien bayar TUNAI) → Kasir → Cari Transaksi → ⚡ Force Void sebagai Admin | Form meminta **penyetuju + PIN** (nama Anda tidak ada di daftar); tanpa PIN ditolak. Dengan PIN orang lain → VOID. Laporan omzet KEMARIN **tidak berubah**; omzet & tutup kasir HARI INI **berkurang** sebesar transaksi itu (baris refund jenis VOID). Force Void transaksi HARI INI tetap tanpa PIN | — | 🤖 diuji otomatis 16/10 — layar belum |
| U61 | Audit T4-3: pasien VIP aktif → buat PERPANJANGAN VIP → bayar → CS aktifkan → Kasir → Cari Transaksi → transaksi membership itu → **Void** | Ditolak dengan pesan UTUH "Transaksi #… adalah perpanjangan/upgrade membership yang SUDAH diaktifkan … hubungi Superadmin" (dulu void diterima dan pasien jadi REGULAR; pesan ber-'#' dulu terpotong). Pasien tetap VIP, sisa kuota utuh. Aktivasi PERTAMA pasien baru tetap bisa di-void | — | 🤖 diuji otomatis 15/10 — layar belum |
| U63 | Bayar dulu T1: pasien dengan tindakan masih PENDING/PROSES → dokter simpan SOAP → kasir bayar (konsul/obat saja) | Pembayaran berhasil; pasien TETAP di antrian perawat (tindakan tidak hilang). Tindakan selesai kemudian → kembali ke kasir sebagai tagihan susulan | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U64 | Bayar dulu T1: pasien bayar obat saat tindakan masih berjalan | Pasien tampil di antrian apotek DAN perawat bersamaan; obat bisa diserahkan tanpa menunggu tindakan selesai | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U65 | Bayar dulu T1: buka halaman tagihan → (di tab lain) dokter tambah obat/tindakan → kembali, klik Bayar | Ditolak 409 "ada item baru"; muat ulang menampilkan item baru. Tidak ada tagihan yang lolos tanpa item itu | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U66 | Bayar dulu T1: FO → ubah status kunjungan lewat dropdown | Pilihan hanya Konsultasi (mulai) dan Batal; tidak ada lagi lompat ke Bayar/Obat/Selesai | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U67 | Bayar dulu T1: tutup kasir saat ada kunjungan hari ini yang menggantung (belum ditagih/belum selesai) | Tetap ditolak dengan daftar kunjungan yang menahan | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U68 | Bayar dulu T1 (Ruling 10): pasien sedang KONSULTASI (belum SOAP) | Perawat MASIH melihat pasien itu di daftarnya dan bisa membuka form upsell tindakan | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U69 | Bayar dulu T1 (Ruling 9): apotek klik Tunda pada pasien yang tindakannya masih berjalan | Tunda diterima (meja apotek menampilkan pasien itu, jadi bisa menangani obatnya); `tgl_janji_kirim` terpasang, tindakan tidak terganggu | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U70 | Bayar dulu T1 (Ruling 12): konsul/obat sudah dibayar, pasien MENOLAK tindakan yang belum dikerjakan → perawat isi alasan lalu klik ✗ Batalkan di halaman tindakan | Tindakan jadi Batal, kuota member kembali, pasien hilang dari antrian perawat, kunjungan COMPLETED → **tutup kasir bisa**. Tindakan yang SUDAH dibayar tidak punya tombol Batalkan; tindakan PROSES/SELESAI ditolak | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U71 | Bayar dulu T1 (I6): kasir membuka antrian bayar untuk pasien yang tindakan lainnya masih PENDING/berjalan | Baris pasien memuat penanda kuning "⏳ tindakan belum selesai" (akan ada tagihan susulan); pasien tanpa tindakan tersisa tidak bertanda | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 1) |
| U73 | Bayar dulu T2 (T2-1/T2-2): setelah SOAP, pasien punya tindakan PENDING (belum dikerjakan) → kasir buka tagihan | Tindakan muncul di tagihan berlabel "belum dikerjakan" + kotak kuning "Tindakan berikut belum dikerjakan — dibayar di muka." dengan centang. Bayar tanpa centang ditolak ("Centang konfirmasi 'dibayar di muka'…"); dengan centang berhasil, pasien masuk antrian perawat (ANTRI_TREATMENT). Tagihan tanpa tindakan prabayar tidak menampilkan kotak/centang | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 2) |
| U74 | Bayar dulu T2 (T2-3): lanjutan U73 — perawat mulai lalu selesaikan tindakan prabayar | Komisi tindakan baru muncul SAAT perawat menyelesaikan (bukan saat bayar), tercatat sekali, terikat transaksi pembayar, bertanggal hari selesai. Tidak ada tagihan susulan untuk tindakan itu; sesudah obat diserahkan kunjungan SELESAI | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 2) |
| U75 | Bayar dulu T2 (T2-4): bayar tindakan di muka (U73) → Kasir → Cari Transaksi → Void sebelum tindakan dikerjakan → lalu perawat klik ✗ Batalkan | Void diterima; tindakan kembali "belum ditagih" (muncul lagi di tagihan), kuota member TIDAK kembali saat void; Batalkan sesudahnya mengembalikan kuota tepat sekali. Bila tindakan sudah SELESAI void ditolak. Kasir belum diberi tahu di layar konfirmasi bahwa tindakan "dilepas" (belum dirancang) | — | ⏳ belum diuji di layar (logikanya ditutup test tahap 2) |
| U76 | Bayar dulu T2 (T2-5): cetak nota transaksi U73 saat tindakan belum dikerjakan, lalu cetak ulang sesudah selesai (A5 dan thermal) | Baris tindakan memuat "dibayar di muka" di kedua cetakan, keduanya; tindakan yang selesai SEBELUM dibayar dan baris Rp 0 kuota/series tidak bertanda. Jumlah baris − diskon = total | — | ⏳ belum diuji di layar (A5+thermal terender, logikanya ditutup test tahap 2) |
| U77 | Bayar dulu T4-1: tindakan dibayar di muka (U73) → Ruang Tindakan → tindakan itu kini punya tombol **↪ Simpan sebagai hak** (bukan ✗ Batalkan) → isi alasan → simpan | Tindakan jadi Batal; pesan "Hak tindakan disimpan"; kunjungan SELESAI bila tak ada sisa lain (tutup kasir tak terhalang). Tindakan yang BELUM dibayar tetap hanya punya ✗ Batalkan | — | ⏳ belum diuji di layar (TestClient + test tahap 4) |
| U78 | Bayar dulu T4-1 (P1): sama dengan U77 tapi tindakannya memakai **kuota membership** / **sesi series ke-2** | Kuota kembali (lihat halaman membership pasien) / sesi kembali tampil di "Pakai Sesi"; TIDAK muncul hak prabayar baru. Untuk **sesi 1 paket**: sesi 1 kembali bisa dipakai, sesi 2..N TIDAK batal | — | ⏳ belum diuji di layar |
| U79 | Bayar dulu T4-2: buka Detail Pasien U77 → kartu **Hak prabayar** (nilai, berlaku sampai, sisa hari) → daftarkan pasien hari ini → **↪ Pakai Hak** → kasir | Tagihan tindakan itu **Rp 0**; nota menulis "Hak prabayar (dibayar sebelumnya)". Di Cari Pasien → + Antrian ada baris "↪ Hak — … (s/d tgl)". Hak yang sudah lewat batas tidak tampil | — | ⏳ belum diuji di layar |
| U80 | Bayar dulu T4-3: tindakan dibayar di muka HARI INI → Kasir → tagihan kunjungan itu → kotak **↩ Tindakan dibayar, belum dikerjakan** → isi alasan → **↩ Kembalikan uang** | Tanpa PIN; pesan "Uang … dikembalikan: Rp … (TUNAI), dibukukan hari ini"; kotak Pengembalian berlabel "refund tindakan"; total transaksi TIDAK berubah; tutup kasir hari ini berkurang sebesar itu. Tindakan kuota/sesi Rp 0 tidak diberi tombol (ada keterangan "Simpan sebagai hak") | — | ⏳ belum diuji di layar (jejak_uji_ui 18/0 di cloud) |
| U81 | Bayar dulu T4-3/T4-5: hak dari transaksi KEMARIN → menu **↪ Hak Tindakan** → baris hak → Kembalikan uang tanpa PIN, lalu dengan PIN orang lain | Tanpa PIN ditolak; dengan PIN penyetuju ≠ pemroses diterima; baris hilang dari daftar; jejak: "refund hari lampau disetujui orang LAIN" | — | ⏳ belum diuji di layar |
| U82 | Bayar dulu T4-4: transaksi yang tindakannya sudah jadi hak (U77) → Void (sukses bayar) / Force Void (tagihan, hari lampau) | Modal menampilkan kotak merah "Tidak bisa di-void — … sudah disimpan sebagai hak pasien"; void ditolak dengan pesan yang sama. Transaksi prabayar biasa: modal menampilkan kotak kuning "N tindakan prabayar akan dilepas" | — | ⏳ belum diuji di layar |
| U83 | Bayar dulu T4-5: menu **↪ Hak Tindakan** sebagai Kasir, lalu sebagai FO | Kasir: daftar hak (nilai, tgl bayar, batas, sisa hari; merah ≤ 30 hari), total nilai berlaku, "Tampilkan juga yang hangus". FO: menu tidak ada, URL langsung 403. Ekspor Finance `refunds_raw` memuat `id_kunjungan_tindakan` untuk refund U80/U81 | — | ⏳ belum diuji di layar |

## F. Pengamatan — temuan yang SENGAJA belum diperbaiki (lihat saja, jangan dianggap gagal)

| ID | Temuan | Yang akan terlihat |
|---|---|---|
| P1 | T31 | Ketik bayar Rp 100.000 untuk tagihan Rp 90.000 → kembalian Rp 10.000 tampil besar, tapi tutup kasir menghitung Rp 100.000 masuk |
| P2 | T14 | Membership → kotak UPGRADE tidak menyebut sisa hari yang hangus |
| P3 | T33 | Jejak §2: `doc_number=NULL` pada setiap transaksi baru (Finance ditunda) |
| P4 | T21 | Laporan Kinerja Dokter: "Estimasi Omzet" memakai harga penuh untuk tindakan kuota |

---

## Hasil per sesi uji

| Tanggal | Penguji | Butir | Laporan jejak | Catatan |
|---|---|---|---|---|
| 2026-10-05 | dr. Hansen | U01–U03, U12 ✅ | jejak_20261005_100402 | Laci dibuka `kasir`, bayar oleh `hansen` masuk expected; tutup 1.150.000 selisih 0. U02 semula salah petunjuk (FO) — dikoreksi. Tutup kasir sempat terblokir 12 kunjungan sisa test booking (dibereskan) |
| 2026-10-05 | dr. Hansen | U16 ✅ | — | Void ditolak karena obat sudah diserahkan → memunculkan modul retur |
| 2026-10-05 | dr. Hansen | U34, U35, U40, U41 ✅ | jejak_20261005_125333 | Retur alergi Cream CP → draf → disetujui `dokter` → alergi tercatat |
| 2026-10-05 | dr. Hansen | U36, U37, U38, U39 ✅ | jejak_20261005_193003 | Azithromycin 5 unit: retur sebagian ×2, tukar lebih mahal, lalu tukar lebih murah atas produk pengganti. Omzet 4 pembaca sepakat (Rp 720.000); stok 9.997 = lot. Memunculkan permintaan peringatan tukar (U44) |

> **U77–U83 langkah demi langkah:** `PANDUAN_UJI_U77_U83.md` (urutan dua hari — U81 butuh transaksi kemarin).
