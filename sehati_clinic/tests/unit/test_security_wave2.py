"""Unit tests untuk Gelombang 2 Keamanan (2026-12-24):
- mask_nik konsisten & tidak membocorkan NIK penuh
- Admin ditolak saat submit SOAP baru (hanya Dokter/Owner/Superadmin)
- audit_pasien_service tidak lagi menulis NIK mentah ke audit_log
"""

from types import SimpleNamespace
from pathlib import Path

from app.core.nik import mask_nik
from app.db.models import StafRoleEnum
from app.web.routes.dokter import bisa_menyetujui_draf


def test_mask_nik_standard_16_digits():
    assert mask_nik("3578123456789012") == "357***********12"
    assert "1234567890" not in mask_nik("3578123456789012")


def test_mask_nik_short_and_empty():
    assert mask_nik(None) is None
    assert mask_nik("") is None
    assert mask_nik("   ") is None
    assert mask_nik("12345") == "*****"
    assert mask_nik("123456") == "123*56"


def test_bisa_menyetujui_draf_menolak_admin_untuk_tulis_soap():
    for allowed in (StafRoleEnum.DOKTER, StafRoleEnum.OWNER, StafRoleEnum.SUPERADMIN):
        assert bisa_menyetujui_draf(SimpleNamespace(role=allowed)) is True
    for denied in (StafRoleEnum.ADMIN, StafRoleEnum.FO, StafRoleEnum.KASIR, StafRoleEnum.PERAWAT, StafRoleEnum.APOTEKER):
        assert bisa_menyetujui_draf(SimpleNamespace(role=denied)) is False


def test_audit_pasien_service_masks_nik_in_audit_log():
    src = (Path(__file__).resolve().parents[2] / "app" / "services" / "audit_pasien_service.py").read_text(encoding="utf-8")
    assert '"nomor_ktp": nik_dilepas' not in src
    assert '"nomor_ktp": mask_nik(nik_dilepas)' in src
