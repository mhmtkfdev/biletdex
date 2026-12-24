from fastapi.testclient import TestClient


def test_uye_rolu_etkinlik_ekleyemez_403(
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


def test_fiyat_artan_siralama(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get("/etkinlikler?siralama=fiyat_artan")
    assert yanit.status_code == 200
    liste = yanit.json()
    assert len(liste) == 2
    assert float(liste[0]["enDusukFiyat"]) == 400.0
    assert float(liste[1]["enDusukFiyat"]) == 820.0


def test_il_ve_kategori_suzgeci(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get(
        f"/etkinlikler?il_id={ornek_veri['istanbul_id']}&kategori_id={ornek_veri['konser_id']}"
    )
    assert yanit.status_code == 200
    liste = yanit.json()
    assert len(liste) == 1
    assert liste[0]["baslik"] == "Büyük Rock Konseri"


def test_etkinlik_detay_fiyatlar_ucuzdan_pahaliya(
    istemci: TestClient, ornek_veri: dict[str, int]
):
    yanit = istemci.get(f"/etkinlikler/{ornek_veri['etkinlik_pahali_id']}")
    assert yanit.status_code == 200
    fiyatlar = yanit.json()["biletFiyatlari"]
    assert len(fiyatlar) == 2
    assert float(fiyatlar[0]["fiyat"]) == 820.0
    assert float(fiyatlar[1]["fiyat"]) == 950.0


def test_sayfalama_ve_toplam_kayit_basligi(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.get("/etkinlikler?sayfa=1&boyut=1")
    assert yanit.status_code == 200
    assert len(yanit.json()) == 1
    assert yanit.headers["X-Toplam-Kayit"] == "2"


def test_ayni_platforma_ikinci_fiyat_409(
    istemci: TestClient, yonetici_baslik: dict[str, str], ornek_veri: dict[str, int]
):
    yanit = istemci.post(
        f"/etkinlikler/{ornek_veri['etkinlik_pahali_id']}/fiyatlar",
        json={"platformId": ornek_veri["biletix_id"], "fiyat": "900.00"},
        headers=yonetici_baslik,
    )
    assert yanit.status_code == 409


def test_olmayan_etkinlik_404(istemci: TestClient):
    assert istemci.get("/etkinlikler/99999").status_code == 404