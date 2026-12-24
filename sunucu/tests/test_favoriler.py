from fastapi.testclient import TestClient


def test_tokensiz_favori_ekleme_401(istemci: TestClient, ornek_veri: dict[str, int]):
    yanit = istemci.post(
        "/favoriler/etkinlikler",
        json={"etkinlikId": ornek_veri["etkinlik_ucuz_id"]},
    )
    assert yanit.status_code == 401


def test_baskasinin_favori_etkinligini_silme_403(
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


def test_baskasinin_favori_kategorisini_silme_403(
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


def test_ayni_favori_409_ve_kendi_favorisini_silme_204(
    istemci: TestClient,
    uye_baslik: dict[str, str],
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