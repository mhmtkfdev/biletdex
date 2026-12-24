import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import {
  ApiHatasi,
  etkinlikDetayGetir,
  favoriEtkinlikEkle,
  favoriEtkinlikleriGetir,
  favoriEtkinlikSil,
} from "../api/istemci";
import { useAuth } from "../baglam/authBaglam";
import type { EtkinlikDetay } from "../tipler";
import { fiyatBicimle, tarihBicimle } from "../yardimcilar/bicimlendirme";

export function EtkinlikDetaySayfasi() {
  const { id } = useParams();
  const { kullanici } = useAuth();
  const yonlendir = useNavigate();

  const [etkinlik, setEtkinlik] = useState<EtkinlikDetay | null>(null);
  const [favoriKayitId, setFavoriKayitId] = useState<number | null>(null);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [hata, setHata] = useState<string | null>(null);
  const [islemYapiliyor, setIslemYapiliyor] = useState(false);

  useEffect(() => {
    const etkinlikId = Number(id);
    if (!etkinlikId) {
      setHata("Geçersiz etkinlik numarası.");
      setYukleniyor(false);
      return;
    }

    setYukleniyor(true);
    setHata(null);

    etkinlikDetayGetir(etkinlikId)
      .then((veri) => setEtkinlik(veri))
      .catch((err) =>
        setHata(err instanceof ApiHatasi ? err.message : "Etkinlik yüklenemedi."),
      )
      .finally(() => setYukleniyor(false));

    if (kullanici) {
      favoriEtkinlikleriGetir()
        .then((liste) => {
          const eslesen = liste.find((f) => f.etkinlikId === etkinlikId);
          setFavoriKayitId(eslesen ? eslesen.id : null);
        })
        .catch(() => setFavoriKayitId(null));
    }
  }, [id, kullanici]);

  async function favoriDegistir() {
    if (!etkinlik) return;
    if (!kullanici) {
      yonlendir("/giris", { state: { nereden: `/etkinlikler/${etkinlik.id}` } });
      return;
    }

    setIslemYapiliyor(true);
    try {
      if (favoriKayitId !== null) {
        await favoriEtkinlikSil(favoriKayitId);
        setFavoriKayitId(null);
      } else {
        const yeni = await favoriEtkinlikEkle(etkinlik.id);
        setFavoriKayitId(yeni.id);
      }
    } catch (err) {
      setHata(err instanceof ApiHatasi ? err.message : "Favori işlemi başarısız.");
    } finally {
      setIslemYapiliyor(false);
    }
  }

  if (yukleniyor) {
    return (
      <div className="durum-kutusu" role="status">
        Fiyat karşılaştırması yükleniyor...
      </div>
    );
  }

  if (hata || !etkinlik) {
    return (
      <div className="durum-kutusu durum-hata" role="alert">
        <h2>Etkinlik Bulunamadı</h2>
        <p>{hata ?? "Aradığınız etkinlik mevcut değil."}</p>
        <Link to="/" className="dugme dugme-ikincil">
          Etkinliklere Dön
        </Link>
      </div>
    );
  }

  const enUcuzStokluFiyat =
    etkinlik.enDusukFiyat !== null ? Number(etkinlik.enDusukFiyat) : null;

  return (
    <div className="sayfa-yigin">
      <Link to="/" className="geri-baglanti">
        ← Tüm Etkinliklere Dön
      </Link>

      <section className="detay-baslik-karti">
        <div className="detay-sol">
          <div className="kart-ust-etiketler">
            <span className="etiket etiket-il">{etkinlik.il.ad}</span>
            <span className="etiket etiket-kategori">{etkinlik.kategori.ad}</span>
          </div>
          <h1>{etkinlik.baslik}</h1>
          <p className="kart-meta">📍 {etkinlik.mekan}</p>
          <p className="kart-meta">🗓️ {tarihBicimle(etkinlik.tarih)}</p>
          {etkinlik.aciklama && <p className="detay-aciklama">{etkinlik.aciklama}</p>}
        </div>

        <div className="detay-sag">
          <div className="detay-en-iyi-fiyat">
            <small>En Uygun Başlangıç Fiyatı</small>
            <strong>{fiyatBicimle(etkinlik.enDusukFiyat)}</strong>
          </div>
          <button
            type="button"
            disabled={islemYapiliyor}
            onClick={favoriDegistir}
            className={`dugme tam-genislik ${
              favoriKayitId !== null ? "dugme-favori-aktif" : "dugme-ikincil"
            }`}
          >
            {favoriKayitId !== null ? "★ Favorilerimde Ekli" : "☆ Favorilere Ekle"}
          </button>
        </div>
      </section>

      <section className="karsilastirma-bolumu">
        <h2>Platform Bilet Fiyatları Karşılaştırması</h2>

        {etkinlik.biletFiyatlari.length === 0 ? (
          <div className="durum-kutusu">
            Bu etkinlik için henüz platform fiyatı girilmemiş.
          </div>
        ) : (
          <div className="tablo-sarmal">
            <table className="fiyat-tablosu">
              <thead>
                <tr>
                  <th>Platform</th>
                  <th>Bilet Türü</th>
                  <th>Durum</th>
                  <th>Fiyat</th>
                  <th>Karşılaştırma</th>
                  <th>İşlem</th>
                </tr>
              </thead>
              <tbody>
                {etkinlik.biletFiyatlari.map((bf) => {
                  const sayisalFiyat = Number(bf.fiyat);
                  const enUygunMu =
                    bf.stoktaVar &&
                    enUcuzStokluFiyat !== null &&
                    sayisalFiyat === enUcuzStokluFiyat;
                  const fark =
                    enUcuzStokluFiyat !== null
                      ? sayisalFiyat - enUcuzStokluFiyat
                      : 0;

                  return (
                    <tr
                      key={bf.id}
                      className={enUygunMu ? "satir-en-uygun" : undefined}
                    >
                      <td>
                        <strong>{bf.platform.ad}</strong>
                      </td>
                      <td>{bf.biletTuru}</td>
                      <td>
                        {bf.stoktaVar ? (
                          <span className="durum-etiket stok-var">Satışta</span>
                        ) : (
                          <span className="durum-etiket stok-yok">Tükendi</span>
                        )}
                      </td>
                      <td className="tablo-fiyat">{fiyatBicimle(bf.fiyat)}</td>
                      <td>
                        {!bf.stoktaVar ? (
                          <span className="fark-metin">Stok dışı</span>
                        ) : enUygunMu ? (
                          <span className="en-uygun-rozet">En Uygun Fiyat</span>
                        ) : (
                          <span className="fark-metin">
                            +{fiyatBicimle(fark)} fark
                          </span>
                        )}
                      </td>
                      <td>
                        <a
                          href={bf.satisUrl ?? bf.platform.webSitesi}
                          target="_blank"
                          rel="noreferrer"
                          className="dugme dugme-birincil dugme-kucuk"
                        >
                          Platforma Git ↗
                        </a>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}