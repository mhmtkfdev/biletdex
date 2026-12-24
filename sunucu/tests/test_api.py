from app.semalar import IlYanit
from fastapi.testclient import TestClient

def test_01_saglik_kontrolu(istemci: TestClient):
    yanit = istemci.get("/saglik")
    assert yanit.status_code == 200
    assert yanit.json()["durum"] == "calisiyor"

def test_02_kayit_basarili_ve_sifre_gizli(istemci: TestClient):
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


def test_03_ayni_eposta_ikinci_kayit_409(istemci: TestClient):
    payload = {"adSoyad": "Ali Yılmaz", "eposta": "ali@ornek.com", "sifre": "Gizli123!"}
    assert istemci.post("/auth/kayit", json=payload).status_code == 201
    ikinci = istemci.post("/auth/kayit", json=payload)
    assert ikinci.status_code == 409


def test_04_giris_token_ve_hatali_sifre_401(istemci: TestClient):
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

def test_05_tokensiz_profil_401(istemci: TestClient):
    yanit = istemci.get("/auth/ben")
    assert yanit.status_code == 401


def test_06_tokensiz_il_ekleme_401(istemci: TestClient):
    yanit = istemci.post("/iller", json={"ad": "Trabzon", "plakaKodu": 61})
    assert yanit.status_code == 401


def test_07_uye_rolu_il_ekleyemez_403(istemci: TestClient, uye_baslik: dict[str, str]):
    yanit = istemci.post("/iller", json={"ad": "Trabzon", "plakaKodu": 61}, headers=uye_baslik)
    assert yanit.status_code == 403


def test_08_uye_rolu_etkinlik_ekleyemez_403(
    istemci: TestClient, uye_baslik: dict[str, str], ornek_veri: dict[str, int]
):
    yanit = istemci.post(
        "/etkinlikler",
        json={
            "baslik": "Yetkisiz Etkinlik",
            "mekan": "Test Mekan",
            "tarih": "2027-05-10T20:00:00Z",
            "ilId": ornek_veri["istanbul_id"],
            "kategoriId": ornek_veri["konser_id"],
        },
        headers=uye_baslik,
    )
    assert yanit.status_code == 403


def test_09_tokensiz_favori_ekleme_401(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.post(
        "/favoriler/etkinlikler",
        json={"etkinlikId": ornek_veri["etkinlik_ucuz_id"]},
    )
    assert yanit.status_code == 401


def test_10_baskasinin_favori_etkinligini_silme_403(
    istemci: TestClient,
    uye_baslik: dict[str, str],
    ikinci_uye_baslik: dict[str, str],
    ornek_veri: dict[str, int],
):
    eklenen = istemci.post(
        "/favoriler/etkinlikler",
        json={"etkinlikId": ornek_veri["etkinlik_ucuz_id"]},
        headers=uye_baslik,
    )
    assert eklenen.status_code == 201
    favori_id = eklenen.json()["id"]

    saldiri = istemci.delete(f"/favoriler/etkinlikler/{favori_id}", headers=ikinci_uye_baslik)
    assert saldiri.status_code == 403


def test_11_baskasinin_favori_kategorisini_silme_403(
    istemci: TestClient,
    uye_baslik: dict[str, str],
    ikinci_uye_baslik: dict[str, str],
    ornek_veri: dict[str, int],
):
    eklenen = istemci.post(
        "/favoriler/kategoriler",
        json={"kategoriId": ornek_veri["konser_id"]},
        headers=uye_baslik,
    )
    assert eklenen.status_code == 201
    favori_id = eklenen.json()["id"]

    saldiri = istemci.delete(f"/favoriler/kategoriler/{favori_id}", headers=ikinci_uye_baslik)
    assert saldiri.status_code == 403

def test_12_fiyat_artan_siralama(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get("/etkinlikler?siralama=fiyat_artan")
    assert yanit.status_code == 200
    liste = yanit.json()
    assert len(liste) == 2
    assert float(liste[0]["enDusukFiyat"]) == 400.0
    assert float(liste[1]["enDusukFiyat"]) == 820.0


def test_13_il_ve_kategori_suzgeci(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get(
        f"/etkinlikler?il_id={ornek_veri['istanbul_id']}&kategori_id={ornek_veri['konser_id']}"
    )
    assert yanit.status_code == 200
    liste = yanit.json()
    assert len(liste) == 1
    assert liste[0]["baslik"] == "Büyük Rock Konseri"


def test_14_etkinlik_detay_fiyatlar_ucuzdan_pahaliya(
    istemci: TestClient, ornek_veri: dict[str, int]
):
    yanit = istemci.get(f"/etkinlikler/{ornek_veri['etkinlik_pahali_id']}")
    assert yanit.status_code == 200
    fiyatlar = yanit.json()["biletFiyatlari"]
    assert len(fiyatlar) == 2
    assert float(fiyatlar[0]["fiyat"]) == 820.0
    assert float(fiyatlar[1]["fiyat"]) == 950.0


def test_15_sayfalama_ve_toplam_kayit_basligi(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get("/etkinlikler?sayfa=1&boyut=1")
    assert yanit.status_code == 200
    assert len(yanit.json()) == 1
    assert yanit.headers["X-Toplam-Kayit"] == "2"


def test_16_ayni_platforma_ikinci_fiyat_409(
    istemci: TestClient, yonetici_baslik: dict[str, str], ornek_veri: dict[str, int]
):
    yanit = istemci.post(
        f"/etkinlikler/{ornek_veri['etkinlik_pahali_id']}/fiyatlar",
        json={"platformId": ornek_veri["biletix_id"], "fiyat": "900.00"},
        headers=yonetici_baslik,
    )
    assert yanit.status_code == 409


def test_17_bagli_etkinligi_olan_il_silinemez_409(
    istemci: TestClient, yonetici_baslik: dict[str, str], ornek_veri: dict[str, int]
):
    yanit = istemci.delete(f"/iller/{ornek_veri['istanbul_id']}", headers=yonetici_baslik)
    assert yanit.status_code == 409


def test_18_ayni_favori_409_kendi_favorisini_silme_204_ve_dogrulama_422(
    istemci: TestClient,
    uye_baslik: dict[str, str],
    yonetici_baslik: dict[str, str],
    ornek_veri: dict[str, int],
):
    ilk = istemci.post(
        "/favoriler/etkinlikler",
        json={"etkinlikId": ornek_veri["etkinlik_pahali_id"]},
        headers=uye_baslik,
    )
    assert ilk.status_code == 201
    tekrar = istemci.post(
        "/favoriler/etkinlikler",
        json={"etkinlikId": ornek_veri["etkinlik_pahali_id"]},
        headers=uye_baslik,
    )
    assert tekrar.status_code == 409

    silme = istemci.delete(f"/favoriler/etkinlikler/{ilk.json()['id']}", headers=uye_baslik)
    assert silme.status_code == 204

    gecersiz_plaka = istemci.post(
        "/iller", json={"ad": "Hayali İl", "plakaKodu": 99}, headers=yonetici_baslik
    )
    assert gecersiz_plaka.status_code == 422
    assert istemci.get("/etkinlikler/99999").status_code == 404