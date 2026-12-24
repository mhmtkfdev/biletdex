from fastapi.testclient import TestClient


def test_tokensiz_il_ekleme_401(istemci: TestClient):
    yanit = istemci.post("/iller", json={"ad": "Trabzon", "plakaKodu": 61})
    assert yanit.status_code == 401


def test_uye_rolu_il_ekleyemez_403(istemci: TestClient, uye_baslik: dict[str, str]):
    yanit = istemci.post("/iller", json={"ad": "Trabzon", "plakaKodu": 61}, headers=uye_baslik)
    assert yanit.status_code == 403


def test_bagli_etkinligi_olan_il_silinemez_409(
    istemci: TestClient, yonetici_baslik: dict[str, str], ornek_veri: dict[str, int]
):
    yanit = istemci.delete(f"/iller/{ornek_veri['istanbul_id']}", headers=yonetici_baslik)
    assert yanit.status_code == 409


def test_gecersiz_plaka_kodu_422(istemci: TestClient, yonetici_baslik: dict[str, str]):
    yanit = istemci.post(
        "/iller", json={"ad": "Hayali İl", "plakaKodu": 99}, headers=yonetici_baslik
    )
    assert yanit.status_code == 422