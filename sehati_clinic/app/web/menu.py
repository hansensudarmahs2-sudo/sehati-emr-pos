"""
Menu navigasi sidebar — config per role.

Format menu item:
    {
        "label": str,           # nama yang tampil di sidebar
        "url": str,             # path target (mis. /web/pasien)
        "icon": str,            # nama symbol di /static/icons/sprite.svg (tanpa prefix "icon-")
        "active_when": str,     # path prefix untuk highlight active state
    }

Group: {"group": str, "items": [...]}

Helper:
    get_menu_for_role(role) → list of groups
    is_active(item_url, current_path) → bool
"""

# Menu definitions — semua possible items
MENU_PASIEN = {
    "label": "Cari Pasien",
    "url": "/web/pasien",
    "icon": "users",
    "active_when": "/web/pasien",
}
MENU_PASIEN_BARU = {
    "label": "Daftar Pasien Baru",
    "url": "/web/pendaftaran-pasien",
    "icon": "user-plus",
    "active_when": "/web/pendaftaran-pasien",
}
MENU_KUNJUNGAN_ANTRIAN = {
    "label": "Antrian Hari Ini",
    "url": "/web/kunjungan",
    "icon": "clipboard-list",
    "active_when": "/web/kunjungan",
}
MENU_BOOKING = {
    "label": "Booking",
    "url": "/web/booking",
    "icon": "calendar",
    "active_when": "/web/booking",
}
MENU_FOLLOWUP = {
    "label": "Follow-up",
    "url": "/web/followup",
    "icon": "bell",
    "active_when": "/web/followup",
}
MENU_OBAT_TERTUNDA = {
    "label": "Obat Tertunda",
    "url": "/web/obat-tertunda",
    "icon": "truck",
    "active_when": "/web/obat-tertunda",
}
MENU_MEMBERSHIP_AKTIVASI = {
    "label": "Aktivasi Membership",
    "url": "/web/membership-aktivasi",
    "icon": "award",
    "active_when": "/web/membership-aktivasi",
}
MENU_DOKTER_ANTRIAN = {
    "label": "Antrian Saya",
    "url": "/web/dokter/antrian",
    "icon": "stethoscope",
    "active_when": "/web/dokter",
    "badge_status": "ANTRI_KONSULTASI",
}
MENU_DRAF_SOAP = {
    # Draf dari apotek (konsultasi online) yang menunggu persetujuan dokter.
    "label": "Draf SOAP Apotek",
    "url": "/web/dokter/draf-soap",
    "icon": "file-edit",
    "active_when": "/web/dokter/draf-soap",
    # Angka merah di sidebar. Dihitung per dokter di build_shell_context —
    # catatan medis yang belum rampung tidak boleh menunggu tanpa ada yang tahu.
    "badge_status": "DRAF_SOAP",
}
MENU_RUANG_TINDAKAN = {
    "label": "Ruang Tindakan",
    "url": "/web/ruang-tindakan/antrian",
    "icon": "syringe",
    "active_when": "/web/ruang-tindakan",
    "badge_status": "ANTRI_TREATMENT",
}
MENU_KASIR = {
    "label": "Kasir / POS",
    "url": "/web/kasir/antrian",
    "icon": "wallet",
    "active_when": "/web/kasir",
    "badge_status": "ANTRI_BAYAR",
}
MENU_KASIR_CARI_TRANSAKSI = {
    "label": "Cari Transaksi",
    "url": "/web/kasir/cari-transaksi",
    "icon": "search",
    "active_when": "/web/kasir/cari-transaksi",
}
MENU_KASIR_HAK_TINDAKAN = {
    # Bayar dulu T4-5: tindakan dibayar tapi belum dipakai (kewajiban klinik) + uang kembali.
    # Peran = KASIR_ROLES (lihat route `kasir_hak_tindakan`).
    "label": "Hak Tindakan",
    "url": "/web/kasir/hak-tindakan",
    "icon": "corner-down-right",
    "active_when": "/web/kasir/hak-tindakan",
}
MENU_KASIR_TUTUP = {
    "label": "Tutup Kasir",
    "url": "/web/kasir/tutup",
    "icon": "receipt",
    "active_when": "/web/kasir/tutup",
}
MENU_APOTEK = {
    "label": "Apotek",
    "url": "/web/apotek",
    "icon": "pill",
    "active_when": "/web/apotek",
    "badge_status": "ANTRI_OBAT",
}
MENU_APOTEK_STOK = {
    "label": "Manajemen Stok",
    "url": "/web/apotek/stok",
    "icon": "package",
    "active_when": "/web/apotek/stok",
}
MENU_PRODUK = {
    "label": "Master Produk",
    "url": "/web/master/produk",
    "icon": "box",
    "active_when": "/web/master/produk",
}
MENU_TREATMENT = {
    "label": "Master Treatment",
    "url": "/web/master/treatment",
    "icon": "sparkles",
    "active_when": "/web/master/treatment",
}
MENU_DIAGNOSA = {
    "label": "Master Diagnosa",
    "url": "/web/master/diagnosa",
    "icon": "activity",
    "active_when": "/web/master/diagnosa",
}
MENU_RACIKAN = {
    "label": "Formula Racikan",
    "url": "/web/master/racikan",
    "icon": "flask-conical",
    "active_when": "/web/master/racikan",
}
MENU_BAHAN = {
    "label": "Master Bahan Klinik",
    "url": "/web/master/bahan",
    "icon": "test-tube",
    "active_when": "/web/master/bahan",
}
MENU_MEMBERSHIP = {
    "label": "Master Membership",
    "url": "/web/master/membership",
    "icon": "award",
    "active_when": "/web/master/membership",
}
MENU_DISTRIBUTOR = {
    "label": "Master Distributor",
    "url": "/web/master/distributor",
    "icon": "truck",
    "active_when": "/web/master/distributor",
}
MENU_LOKASI = {
    "label": "Lokasi Pengiriman",
    "url": "/web/master/lokasi-pengiriman",
    "icon": "map-pin",
    "active_when": "/web/master/lokasi-pengiriman",
}
MENU_PEMESANAN = {
    "label": "Pemesanan / PO",
    "url": "/web/pengadaan/pemesanan",
    "icon": "shopping-cart",
    "active_when": "/web/pengadaan/pemesanan",
}
MENU_OPNAME = {
    "label": "Stock Opname",
    "url": "/web/pengadaan/opname",
    "icon": "check-square",
    "active_when": "/web/pengadaan/opname",
}
MENU_RETUR = {
    "label": "Retur Produk",
    "url": "/web/pengadaan/retur",
    "icon": "undo-2",
    "active_when": "/web/pengadaan/retur",
}
MENU_MUTASI = {
    "label": "History Mutasi",
    "url": "/web/pengadaan/mutasi",
    "icon": "arrow-left-right",
    "active_when": "/web/pengadaan/mutasi",
}
MENU_REPORTS = {
    "label": "Rekap & Laporan",
    "url": "/web/reports",
    "icon": "bar-chart-3",
    "active_when": "/web/reports",
}
MENU_EXPORT = {
    "label": "Raw Data Export",
    "url": "/web/export",
    "icon": "download",
    "active_when": "/web/export",
}
MENU_FINANCE_EXPORT = {
    "label": "Export ke Finance",
    "url": "/web/finance-export",
    "icon": "upload",
    "active_when": "/web/finance-export",
}
MENU_CLINICAL_EXPORT = {
    # Paket KLINIS ber-pseudonim untuk Oracle / Council AI. Sengaja TERPISAH dari
    # "Export ke Finance": isinya SOAP + teks bebas seluruh pasien, hak aksesnya
    # sendiri (CLINICAL_EXPORT_ROLES), dan paketnya terenkripsi age.
    # Hanya Owner/Superadmin.
    "label": "Export Paket Klinis",
    "url": "/web/clinical-export",
    "icon": "dna",
    "active_when": "/web/clinical-export",
}
MENU_SETTINGS_KLINIK = {
    "label": "Profil Klinik",
    "url": "/web/settings/klinik",
    "icon": "building-2",
    "active_when": "/web/settings",
}
MENU_STAF = {
    "label": "Kelola Staf",
    "url": "/web/staf",
    "icon": "user-cog",
    "active_when": "/web/staf",
}
MENU_TEBUS_RESEP = {
    # Kanal penebusan resep di apotek: resep luar, konsultasi online, tebus lanjut.
    "label": "Tebus Resep",
    "url": "/web/apotek/tebus-resep",
    "icon": "file-text",
    "active_when": "/web/apotek/tebus-resep",
}
MENU_AUDIT_PASIEN = {
    # Alat maintenance (task #18 Lapis-2), bukan menu harian. Sengaja hanya muncul
    # untuk Owner/Superadmin: layarnya menampilkan data beberapa pasien berdampingan.
    "label": "Audit ID Pasien",
    "url": "/web/audit-pasien",
    "icon": "id-card",
    "active_when": "/web/audit-pasien",
}
MENU_PROFIL = {
    "label": "Profil & Password",
    "url": "/web/profil",
    "icon": "settings",
    "active_when": "/web/profil",
}


# Menu config per role — group dengan items
_MENU_BY_ROLE = {
    "Owner": [
        {"group": "Operasional", "items": [
            MENU_PASIEN, MENU_PASIEN_BARU, MENU_KUNJUNGAN_ANTRIAN, MENU_BOOKING, MENU_FOLLOWUP, MENU_OBAT_TERTUNDA, MENU_MEMBERSHIP_AKTIVASI,
            MENU_KASIR, MENU_KASIR_TUTUP, MENU_KASIR_CARI_TRANSAKSI, MENU_KASIR_HAK_TINDAKAN, MENU_APOTEK, MENU_TEBUS_RESEP, MENU_APOTEK_STOK,
        ]},
        {"group": "Klinis", "items": [
            MENU_DOKTER_ANTRIAN, MENU_DRAF_SOAP, MENU_RUANG_TINDAKAN,
        ]},
        {"group": "Pengadaan", "items": [
            MENU_PEMESANAN, MENU_OPNAME, MENU_RETUR, MENU_MUTASI,
        ]},
        {"group": "Master Data", "items": [
            MENU_TREATMENT, MENU_DIAGNOSA, MENU_BAHAN, MENU_PRODUK, MENU_RACIKAN, MENU_MEMBERSHIP, MENU_DISTRIBUTOR, MENU_LOKASI,
        ]},
        {"group": "Manajemen", "items": [
            MENU_STAF, MENU_REPORTS, MENU_EXPORT, MENU_FINANCE_EXPORT,
            MENU_CLINICAL_EXPORT, MENU_AUDIT_PASIEN,
        ]},
        {"group": "Settings", "items": [
            MENU_SETTINGS_KLINIK,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Superadmin": [
        {"group": "Operasional", "items": [
            MENU_PASIEN, MENU_PASIEN_BARU, MENU_KUNJUNGAN_ANTRIAN, MENU_BOOKING, MENU_FOLLOWUP, MENU_OBAT_TERTUNDA, MENU_MEMBERSHIP_AKTIVASI,
            MENU_KASIR, MENU_KASIR_TUTUP, MENU_KASIR_CARI_TRANSAKSI, MENU_KASIR_HAK_TINDAKAN, MENU_APOTEK, MENU_TEBUS_RESEP, MENU_APOTEK_STOK,
        ]},
        {"group": "Klinis", "items": [
            MENU_DOKTER_ANTRIAN, MENU_DRAF_SOAP, MENU_RUANG_TINDAKAN,
        ]},
        {"group": "Pengadaan", "items": [
            MENU_PEMESANAN, MENU_OPNAME, MENU_RETUR, MENU_MUTASI,
        ]},
        {"group": "Master Data", "items": [
            MENU_TREATMENT, MENU_DIAGNOSA, MENU_BAHAN, MENU_PRODUK, MENU_RACIKAN, MENU_MEMBERSHIP, MENU_DISTRIBUTOR, MENU_LOKASI,
        ]},
        {"group": "Manajemen", "items": [
            MENU_STAF, MENU_REPORTS, MENU_FINANCE_EXPORT,
            MENU_CLINICAL_EXPORT, MENU_AUDIT_PASIEN,
        ]},
        {"group": "Settings", "items": [
            MENU_SETTINGS_KLINIK,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Purchasing": [
        {"group": "Pengadaan", "items": [
            MENU_PEMESANAN, MENU_OPNAME, MENU_RETUR, MENU_MUTASI,
        ]},
        {"group": "Master Data", "items": [
            MENU_DISTRIBUTOR, MENU_LOKASI,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Admin": [
        {"group": "Operasional", "items": [
            MENU_PASIEN, MENU_PASIEN_BARU, MENU_KUNJUNGAN_ANTRIAN, MENU_BOOKING, MENU_FOLLOWUP, MENU_OBAT_TERTUNDA, MENU_MEMBERSHIP_AKTIVASI,
            MENU_KASIR_CARI_TRANSAKSI, MENU_KASIR_HAK_TINDAKAN,
        ]},
        {"group": "Manajemen", "items": [
            MENU_REPORTS,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Dokter": [
        {"group": "Klinis", "items": [
            MENU_DOKTER_ANTRIAN, MENU_DRAF_SOAP, MENU_RUANG_TINDAKAN, MENU_PASIEN,
        ]},
        # REPORTS-COMPART (#324): Dokter bisa akses Kinerja Saya
        {"group": "Laporan", "items": [
            MENU_REPORTS,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Perawat": [
        {"group": "Klinis", "items": [
            MENU_RUANG_TINDAKAN, MENU_PASIEN,
        ]},
        # Perawat bisa lihat Komisi Saya (REPORTS-COMPART)
        {"group": "Laporan", "items": [
            MENU_REPORTS,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Kasir": [
        {"group": "Operasional", "items": [
            MENU_KASIR, MENU_KASIR_TUTUP, MENU_KASIR_CARI_TRANSAKSI, MENU_KASIR_HAK_TINDAKAN, MENU_PASIEN, MENU_BOOKING, MENU_FOLLOWUP, MENU_OBAT_TERTUNDA, MENU_MEMBERSHIP_AKTIVASI,
        ]},
        # REPORTS-COMPART (#324): Kasir bisa akses Rekap Shift Saya
        {"group": "Laporan", "items": [
            MENU_REPORTS,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "Apoteker": [
        {"group": "Operasional", "items": [
            MENU_APOTEK, MENU_TEBUS_RESEP, MENU_APOTEK_STOK, MENU_OBAT_TERTUNDA,
        ]},
        {"group": "Pengadaan", "items": [
            MENU_PEMESANAN,
        ]},
        {"group": "Laporan", "items": [
            MENU_REPORTS,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
    "FO": [
        {"group": "Operasional", "items": [
            MENU_PASIEN, MENU_PASIEN_BARU, MENU_KUNJUNGAN_ANTRIAN, MENU_BOOKING, MENU_FOLLOWUP, MENU_OBAT_TERTUNDA, MENU_MEMBERSHIP_AKTIVASI,
        ]},
        {"group": "Akun", "items": [MENU_PROFIL]},
    ],
}


def get_menu_for_role(role: str) -> list[dict]:
    """Return list of menu groups untuk role tertentu. Empty list kalau role unknown."""
    return _MENU_BY_ROLE.get(role, [])


def is_active(item_url_prefix: str, current_path: str) -> bool:
    """Cek apakah menu item active berdasarkan current URL path."""
    if not item_url_prefix or not current_path:
        return False
    return current_path.startswith(item_url_prefix)


__all__ = ["get_menu_for_role", "is_active"]
