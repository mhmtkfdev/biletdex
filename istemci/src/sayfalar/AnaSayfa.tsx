import { useEffect, useState, type FormEvent } from "react";
import { Link, useSearchParams } from "react-router";
import {
  ApiHatasi,
  etkinlikleriGetir,
  favoriKategoriEkle,
  illeriGetir,
  kategorileriGetir,
} from "../api/istemci";
import { useAuth } from "../baglam/authBaglam";
import type { EtkinlikOzet, Il, Kategori, SiralamaTuru } from "../tipler";
import { fiyatBicimle, tarihBicimle } from "../yardimcilar/bicimlendirme";

const SAYFA_BOYUTU = 9;

export function AnaSayfa() {
  const { kullanici } = useAuth();
  const [parametreler, setParametreler] = useSearchParams();

  const seciliIl = parametreler.get("il") ?? "";
  const seciliKategori = parametreler.get("kategori") ?? "";
  const aramaParam = parametreler.get("q") ?? "";
  const siralama =
    (parametreler.get("siralama") as SiralamaTuru | null) ?? "fiyat_artan";
  const sayfa = Math.max(1, Number(parametreler.get("sayfa") ?? "1"));

  const [aramaGirdisi, setAramaGirdisi] = useState(aramaParam);
  const [iller, setIller] = useState<Il[]>([]);
  const [kategoriler, setKategoriler] = useState<Kategori[]>([]);
  const [etkinlikler, setEtkinlikler] = useState<EtkinlikOzet[]>([]);
  const [toplamKayit, setToplamKayit] = useState(0);
  const [yukleniyor, setYukleniyor] = useState(true);
  const [hata, setHata] = useState<string | null>(null);
  const [bilgiMesaji, setBilgiMesaji] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([illeriGetir(), kategorileriGetir()])
      .then(([ilListesi, katListesi]) => {
        setIller(ilListesi);
        setKategoriler(katListesi);
      })
      .catch(() => {
        setHata("İl ve kategori filtreleri yüklenemedi.");
      });
  }, []);

  useEffect(() => {
    const denetleyici = new AbortController();
    setYukleniyor(true);
    setHata(null);

    etkinlikleriGetir(
      {
        ilId: seciliIl || undefined,
        kategoriId: seciliKategori || undefined,
        arama: aramaParam || undefined,
        siralama,
        sayfa,
        boyut: SAYFA_BOYUTU,
      },
      denetleyici.signal,
    )
      .then((sonuc) => {
        setEtkinlikler(sonuc.veriler);
        setToplamKayit(sonuc.toplamKayit);
      })
      .catch((err: unknown) => {
        if (err instanceof DOMException && err.name === "AbortError") return;
        setHata(
          err instanceof ApiHatasi
            ? err.message
            : "Etkinlikler yüklenirken bir sorun oluştu.",
        );
      })
      .finally(() => {
        if (!denetleyici.signal.aborted) {
          setYukleniyor(false);
        }
      });

    return () => denetleyici.abort();
  }, [seciliIl, seciliKategori, aramaParam, siralama, sayfa]);

  function filtreGuncelle(anahtar: string, deger: string) {
    const yeni = new URLSearchParams(parametreler);
    if (deger) {
      yeni.set(anahtar, deger);
    } else {
      yeni.delete(anahtar);
    }
    if (anahtar !== "sayfa") {
      yeni.set("sayfa", "1");
    }
    setParametreler(yeni);
  }

  function aramaGonder(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    filtreGuncelle("q", aramaGirdisi.trim());
  }

  function filtreleriSifirla() {
    setAramaGirdisi("");
    setParametreler({});
  }

  async function seciliKategoriyiFavorile() {
    if (!seciliKategori) return;
    setBilgiMesaji(null);
    try {
      await favoriKategoriEkle(Number(seciliKategori));
      setBilgiMesaji("Kategori favorilerinize eklendi.");
    } catch (err) {
      setBilgiMesaji(
        err instanceof ApiHatasi ? err.message : "Kategori favorilenemedi.",
      );
    }
  }

  const toplamSayfa = Math.max(1, Math.ceil(toplamKayit / SAYFA_BOYUTU));

  return (
    <div className="sayfa-yigin">
      <section className="vitrin-baslik">
        <div>
          <h1>Etkinlik Biletlerini Tek Ekranda Karşılaştır</h1>
          <p>
            Şehrinizdeki konser, tiyatro, stand-up ve festivallerin Biletix, Passo,
            Bubilet ve Biletinial fiyatlarını en ucuzdan pahalıya sıralayın.
          </p>
        </div>
      </section>

      <section className="filtre-paneli" aria-label="Etkinlik filtreleri">
        <form onSubmit={aramaGonder} className="arama-satiri">
          <input
            type="search"
            value={aramaGirdisi}
            onChange={(e) => setAramaGirdisi(e.target.value)}
            placeholder="Etkinlik veya mekân ara (ör. Harbiye, Tiyatro, KTÜ)..."
            aria-label="Etkinlik veya mekân ara"
          />
          <button type="submit" className="dugme dugme-birincil">
            Ara
          </button>
        </form>

        <div className="filtre-satiri">
          <label className="filtre-etiket">
            <span>İl</span>
            <select
              value={seciliIl}
              onChange={(e) => filtreGuncelle("il", e.target.value)}
            >
              <option value="">Tüm İller</option>
              {iller.map((il) => (
                <option key={il.id} value={String(il.id)}>
                  {il.ad}
                </option>
              ))}
            </select>
          </label>

          <label className="filtre-etiket">
            <span>Kategori</span>
            <select
              value={seciliKategori}
              onChange={(e) => filtreGuncelle("kategori", e.target.value)}
            >
              <option value="">Tüm Kategoriler</option>
              {kategoriler.map((kat) => (
                <option key={kat.id} value={String(kat.id)}>
                  {kat.ad}
                </option>
              ))}
            </select>
          </label>

          <label className="filtre-etiket">
            <span>Sıralama</span>
            <select
              value={siralama}
              onChange={(e) => filtreGuncelle("siralama", e.target.value)}
            >
              <option value="fiyat_artan">En Düşük Fiyat Önce</option>
              <option value="fiyat_azalan">En Yüksek Fiyat Önce</option>
              <option value="tarih_yaklasan">Tarihi Yaklaşanlar</option>
              <option value="yeni_eklenen">Yeni Eklenenler</option>
            </select>
          </label>

          <div className="filtre-eylemler">
            {kullanici && seciliKategori && (
              <button
                type="button"
                onClick={seciliKategoriyiFavorile}
                className="dugme dugme-ikincil"
              >
                ★ Kategoriyi Favorile
              </button>
            )}
            {(seciliIl || seciliKategori || aramaParam) && (
              <button
                type="button"
                onClick={filtreleriSifirla}
                className="dugme dugme-hayalet"
              >
                Süzgeci Temizle
              </button>
            )}
          </div>
        </div>

        {bilgiMesaji && (
          <p className="bildirim bildirim-bilgi" role="status">
            {bilgiMesaji}
          </p>
        )}
      </section>

      {yukleniyor ? (
        <div className="durum-kutusu" role="status">
          Etkinlik ve bilet fiyatları yükleniyor...
        </div>
      ) : hata ? (
        <div className="durum-kutusu durum-hata" role="alert">
          <p>{hata}</p>
        </div>
      ) : etkinlikler.length === 0 ? (
        <div className="durum-kutusu">
          <h2>Eşleşen etkinlik bulunamadı</h2>
          <p>Farklı bir il veya kategori seçerek tekrar deneyebilirsiniz.</p>
          <button
            type="button"
            onClick={filtreleriSifirla}
            className="dugme dugme-ikincil"
          >
            Tüm Etkinlikleri Göster
          </button>
        </div>
      ) : (
        <>
          <div className="sonuc-ust-bilgi">
            <span>
              Toplam <strong>{toplamKayit}</strong> etkinlik bulundu
            </span>
          </div>

          <div className="etkinlik-izgara">
            {etkinlikler.map((etkinlik) => (
              <article key={etkinlik.id} className="etkinlik-karti">
                <div className="kart-ust-etiketler">
                  <span className="etiket etiket-il">{etkinlik.il.ad}</span>
                  <span className="etiket etiket-kategori">
                    {etkinlik.kategori.ad}
                  </span>
                </div>

                <h2 className="kart-baslik">
                  <Link to={`/etkinlikler/${etkinlik.id}`}>
                    {etkinlik.baslik}
                  </Link>
                </h2>

                <p className="kart-meta">📍 {etkinlik.mekan}</p>
                <p className="kart-meta">🗓️ {tarihBicimle(etkinlik.tarih)}</p>

                <div className="kart-fiyat-seridi">
                  <div>
                    <small className="fiyat-ust-not">
                      {etkinlik.platformSayisi} platformda en uygun
                    </small>
                    <div className="en-dusuk-fiyat">
                      {fiyatBicimle(etkinlik.enDusukFiyat)}
                    </div>
                  </div>
                  <Link
                    to={`/etkinlikler/${etkinlik.id}`}
                    className="dugme dugme-birincil dugme-kucuk"
                  >
                    Fiyatları Gör
                  </Link>
                </div>
              </article>
            ))}
          </div>

          <nav className="sayfalama" aria-label="Sayfalama">
            <button
              type="button"
              disabled={sayfa <= 1}
              onClick={() => filtreGuncelle("sayfa", String(sayfa - 1))}
              className="dugme dugme-ikincil"
            >
              Önceki
            </button>
            <span className="sayfa-bilgisi">
              Sayfa {sayfa} / {toplamSayfa}
            </span>
            <button
              type="button"
              disabled={sayfa >= toplamSayfa}
              onClick={() => filtreGuncelle("sayfa", String(sayfa + 1))}
              className="dugme dugme-ikincil"
            >
              Sonraki
            </button>
          </nav>
        </>
      )}
    </div>
  );
}