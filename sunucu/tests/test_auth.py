from fastapi.testclient import TestClient


def test_saglik_kontrolu(istemci: TestClient):
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json()["durum"] == "calisiyor"


def test_kayit_basarili_ve_sifre_gizli(istemci: TestClient):
    yanit = istemci.post(
        "/auth/kayit",
        json={"adSoyad": "Yeni Kullanıcı", "eposta": "yeni@ornek.com", "sifre": "Gizli123!"},
    )
    assert yanit.status_code == 201
    veri = yanit.json()
    assert veri["adSoyad"] == "Yeni Kullanıcı"
    assert veri["rol"] == "uye"
    assert "sifre" not in veri
    assert "sifreOzeti" not in veri
    assert "sifre_ozeti" not in veri


def test_ayni_eposta_ikinci_kayit_409(istemci: TestClient):
    payload = {"adSoyad": "Ali Yılmaz", "eposta": "ali@ornek.com", "sifre": "Gizli123!"}
    assert istemci.post("/auth/kayit", json=payload).status_code == 201
    ikinci = istemci.post("/auth/kayit", json=payload)
    assert ikinci.status_code == 409


def test_giris_token_ve_hatali_sifre_401(istemci: TestClient):
    istemci.post(
        "/auth/kayit",
        json={"adSoyad": "Zeynep Kaya", "eposta": "zeynep@ornek.com", "sifre": "DogruSifre1"},
    )
    basarili = istemci.post(
        "/auth/token",
        data={"username": "zeynep@ornek.com", "password": "DogruSifre1"},
    )
    assert basarili.status_code == 200
    assert "access_token" in basarili.json()

    hatali = istemci.post(
        "/auth/token",
        data={"username": "zeynep@ornek.com", "password": "YanlisSifre"},
    )
    assert hatali.status_code == 401


def test_tokensiz_profil_401(istemci: TestClient):
    yanit = istemci.get("/auth/ben")
    assert yanit.status_code == 401