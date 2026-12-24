import { useEffect, useState } from "react";
import { Link } from "react-router";
import {
  ApiHatasi,
  favoriEtkinlikleriGetir,
  favoriEtkinlikSil,
  favoriKategorileriGetir,
  favoriKategoriSil,
} from "../api/istemci";
import type { FavoriEtkinlik, FavoriKategori } from "../tipler";
import { fiyatBicimle, tarihBicimle } from "../yardimcilar/bicimlendirme";

export function FavorilerimSayfasi() {
  const [favoriEtkinlikler, setFavoriEtkinlikler] = useState<FavoriEtkinlik[]>([]);
  const [favoriKategoriler, setFavoriKategoriler] = useState<FavoriKategori[]>([]);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [hata, setHata] = useState<string | null>(null);

  useEffect(() => {
    setYukleniyor(true);
    Promise.all([favoriEtkinlikleriGetir(), favoriKategorileriGetir()])
      .then(([etkListesi, katListesi]) => {
        setFavoriEtkinlikler(etkListesi);
        setFavoriKategoriler(katListesi);
      })
      .catch((err) =>
        setHata(
          err instanceof ApiHatasi ? err.message : "Favoriler yüklenemedi.",
        ),
      )
      .finally(() => setYukleniyor(false));
  }, []);

  async function etkinlikCikar(favoriId: number) {
    try {
      await favoriEtkinlikSil(favoriId);
      setFavoriEtkinlikler((onceki) => onceki.filter((f) => f.id !== favoriId));
    } catch (err) {
      setHata(
        err instanceof ApiHatasi ? err.message : "Favori etkinlik silinemedi.",
      );
    }
  }

  async function kategoriCikar(favoriId: number) {
    try {
      await favoriKategoriSil(favoriId);
      setFavoriKategoriler((onceki) => onceki.filter((k) => k.id !== favoriId));
    } catch (err) {
      setHata(
        err instanceof ApiHatasi ? err.message : "Favori kategori silinemedi.",
      );
    }
  }

  if (yukleniyor) {
    return (
      <div className="durum-kutusu" role="status">
        Favorileriniz yükleniyor...
      </div>
    );
  }

  return (
    <div className="sayfa-yigin">
      <header className="sayfa-baslik">
        <h1>Favorilerim</h1>
        <p>Takip ettiğiniz kategorilere ve kaydettiğiniz etkinliklere hızlıca ulaşın.</p>
      </header>

      {hata && (
        <div className="bildirim bildirim-hata" role="alert">
          {hata}
        </div>
      )}

      <section className="panel-karti">
        <h2>Favori Kategorilerim ({favoriKategoriler.length})</h2>
        {favoriKategoriler.length === 0 ? (
          <p className="bos-not">
            Henüz favori kategoriniz yok. Ana sayfada bir kategori seçip{" "}
            <strong>"★ Kategoriyi Favorile"</strong> düğmesiyle ekleyebilirsiniz.
          </p>
        ) : (
          <div className="kategori-cips-listesi">
            {favoriKategoriler.map((fk) => (
              <div key={fk.id} className="kategori-cips">
                <Link to={`/?kategori=${fk.kategoriId}`} className="cips-baglanti">
                  {fk.kategori.ad}
                </Link>
                <button
                  type="button"
                  onClick={() => kategoriCikar(fk.id)}
                  className="cips-sil"
                  aria-label={`${fk.kategori.ad} kategorisini favorilerden çıkar`}
                  title="Favorilerden çıkar"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="sayfa-yigin">
        <h2>Favori Etkinliklerim ({favoriEtkinlikler.length})</h2>
        {favoriEtkinlikler.length === 0 ? (
          <div className="durum-kutusu">
            <p>Henüz favorilerinize eklediğiniz bir etkinlik bulunmuyor.</p>
            <Link to="/" className="dugme dugme-birincil">
              Etkinlikleri Keşfet
            </Link>
          </div>
        ) : (
          <div className="etkinlik-izgara">
            {favoriEtkinlikler.map((fav) => (
              <article key={fav.id} className="etkinlik-karti">
                <div className="kart-ust-etiketler">
                  <span className="etiket etiket-il">{fav.etkinlik.il.ad}</span>
                  <span className="etiket etiket-kategori">
                    {fav.etkinlik.kategori.ad}
                  </span>
                </div>

                <h3 className="kart-baslik">
                  <Link to={`/etkinlikler/${fav.etkinlikId}`}>
                    {fav.etkinlik.baslik}
                  </Link>
                </h3>

                <p className="kart-meta">📍 {fav.etkinlik.mekan}</p>
                <p className="kart-meta">🗓️ {tarihBicimle(fav.etkinlik.tarih)}</p>

                <div className="kart-fiyat-seridi">
                  <div>
                    <small className="fiyat-ust-not">En uygun fiyat</small>
                    <div className="en-dusuk-fiyat">
                      {fiyatBicimle(fav.etkinlik.enDusukFiyat)}
                    </div>
                  </div>
                  <div className="kart-eylem-grubu">
                    <Link
                      to={`/etkinlikler/${fav.etkinlikId}`}
                      className="dugme dugme-birincil dugme-kucuk"
                    >
                      Karşılaştır
                    </Link>
                    <button
                      type="button"
                      onClick={() => etkinlikCikar(fav.id)}
                      className="dugme dugme-tehlike dugme-kucuk"
                    >
                      Çıkar
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}