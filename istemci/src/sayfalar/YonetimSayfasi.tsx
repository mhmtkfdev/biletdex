import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router";
import {
  ApiHatasi,
  biletFiyatiEkle,
  biletFiyatiSil,
  etkinlikDetayGetir,
  etkinlikleriGetir,
  etkinlikOlustur,
  etkinlikSil,
  ilEkle,
  illeriGetir,
  kategoriEkle,
  kategorileriGetir,
  platformEkle,
  platformlariGetir,
} from "../api/istemci";
import type {
  EtkinlikDetay,
  EtkinlikOzet,
  Il,
  Kategori,
  Platform,
} from "../tipler";
import { fiyatBicimle, tarihBicimle } from "../yardimcilar/bicimlendirme";

export function YonetimSayfasi() {
  const [iller, setIller] = useState<Il[]>([]);
  const [kategoriler, setKategoriler] = useState<Kategori[]>([]);
  const [platformlar, setPlatformlar] = useState<Platform[]>([]);
  const [etkinlikler, setEtkinlikler] = useState<EtkinlikOzet[]>([]);
  const [seciliDetay, setSeciliDetay] = useState<EtkinlikDetay | null>(null);

  const [yukleniyor, setYukleniyor] = useState(true);
  const [mesaj, setMesaj] = useState<{ metin: string; tur: "basari" | "hata" } | null>(
    null,
  );

  // Yeni etkinlik formu state'leri
  const [baslik, setBaslik] = useState("");
  const [mekan, setMekan] = useState("");
  const [tarih, setTarih] = useState("");
  const [ilId, setIlId] = useState("");
  const [kategoriId, setKategoriId] = useState("");
  const [aciklama, setAciklama] = useState("");

  // Bilet fiyatı ekleme formu state'leri
  const [fiyatEtkinlikId, setFiyatEtkinlikId] = useState("");
  const [platformId, setPlatformId] = useState("");
  const [fiyat, setFiyat] = useState("");
  const [biletTuru, setBiletTuru] = useState("Genel Giriş");
  const [satisUrl, setSatisUrl] = useState("");
  const [stoktaVar, setStoktaVar] = useState(true);

  // Hızlı tanım ekleme state'leri
  const [yeniIlAd, setYeniIlAd] = useState("");
  const [yeniPlaka, setYeniPlaka] = useState("");
  const [yeniKategoriAd, setYeniKategoriAd] = useState("");
  const [yeniPlatformAd, setYeniPlatformAd] = useState("");
  const [yeniPlatformSite, setYeniPlatformSite] = useState("");

  async function verileriYenile(secilecekEtkinlikId?: number) {
    setYukleniyor(true);
    try {
      const [ilList, katList, platList, etkSonuc] = await Promise.all([
        illeriGetir(),
        kategorileriGetir(),
        platformlariGetir(),
        etkinlikleriGetir({ siralama: "yeni_eklenen", sayfa: 1, boyut: 50 }),
      ]);
      setIller(ilList);
      setKategoriler(katList);
      setPlatformlar(platList);
      setEtkinlikler(etkSonuc.veriler);

      if (!ilId && ilList[0]) setIlId(String(ilList[0].id));
      if (!kategoriId && katList[0]) setKategoriId(String(katList[0].id));
      if (!platformId && platList[0]) setPlatformId(String(platList[0].id));

      const hedefId =
        secilecekEtkinlikId ??
        (fiyatEtkinlikId ? Number(fiyatEtkinlikId) : etkSonuc.veriler[0]?.id);
      if (hedefId) {
        setFiyatEtkinlikId(String(hedefId));
        const detay = await etkinlikDetayGetir(hedefId);
        setSeciliDetay(detay);
      }
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Yönetim verileri alınamadı.",
        tur: "hata",
      });
    } finally {
      setYukleniyor(false);
    }
  }

  useEffect(() => {
    void verileriYenile();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function seciliEtkinlikDegistir(yeniIdStr: string) {
    setFiyatEtkinlikId(yeniIdStr);
    const sayisal = Number(yeniIdStr);
    if (!sayisal) {
      setSeciliDetay(null);
      return;
    }
    try {
      const detay = await etkinlikDetayGetir(sayisal);
      setSeciliDetay(detay);
    } catch {
      setSeciliDetay(null);
    }
  }

  async function yeniEtkinlikKaydet(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMesaj(null);
    try {
      const olusan = await etkinlikOlustur({
        baslik: baslik.trim(),
        mekan: mekan.trim(),
        tarih: new Date(tarih).toISOString(),
        ilId: Number(ilId),
        kategoriId: Number(kategoriId),
        aciklama: aciklama.trim() || undefined,
      });
      setBaslik("");
      setMekan("");
      setTarih("");
      setAciklama("");
      setMesaj({
        metin: `"${olusan.baslik}" etkinliği oluşturuldu. Şimdi platform fiyatlarını ekleyebilirsiniz.`,
        tur: "basari",
      });
      await verileriYenile(olusan.id);
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Etkinlik eklenemedi.",
        tur: "hata",
      });
    }
  }

  async function yeniFiyatKaydet(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    if (!fiyatEtkinlikId) return;
    setMesaj(null);
    try {
      await biletFiyatiEkle(Number(fiyatEtkinlikId), {
        platformId: Number(platformId),
        fiyat: Number(fiyat),
        biletTuru: biletTuru.trim(),
        satisUrl: satisUrl.trim() || undefined,
        stoktaVar,
      });
      setFiyat("");
      setSatisUrl("");
      setMesaj({ metin: "Platform bilet fiyatı eklendi.", tur: "basari" });
      await verileriYenile(Number(fiyatEtkinlikId));
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Fiyat eklenemedi.",
        tur: "hata",
      });
    }
  }

  async function fiyatKaydiSil(fiyatId: number) {
    if (!seciliDetay) return;
    setMesaj(null);
    try {
      await biletFiyatiSil(seciliDetay.id, fiyatId);
      setMesaj({ metin: "Bilet fiyatı silindi.", tur: "basari" });
      await verileriYenile(seciliDetay.id);
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Fiyat silinemedi.",
        tur: "hata",
      });
    }
  }

  async function mevcutEtkinligiSil(id: number) {
    setMesaj(null);
    try {
      await etkinlikSil(id);
      setMesaj({ metin: "Etkinlik silindi.", tur: "basari" });
      await verileriYenile();
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Etkinlik silinemedi.",
        tur: "hata",
      });
    }
  }

  async function hizliIlKaydet(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMesaj(null);
    try {
      await ilEkle({ ad: yeniIlAd.trim(), plakaKodu: Number(yeniPlaka) });
      setYeniIlAd("");
      setYeniPlaka("");
      setMesaj({ metin: "Yeni il eklendi.", tur: "basari" });
      await verileriYenile();
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "İl eklenemedi.",
        tur: "hata",
      });
    }
  }

  async function hizliKategoriKaydet(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMesaj(null);
    try {
      await kategoriEkle({ ad: yeniKategoriAd.trim() });
      setYeniKategoriAd("");
      setMesaj({ metin: "Yeni kategori eklendi.", tur: "basari" });
      await verileriYenile();
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Kategori eklenemedi.",
        tur: "hata",
      });
    }
  }

  async function hizliPlatformKaydet(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setMesaj(null);
    try {
      await platformEkle({
        ad: yeniPlatformAd.trim(),
        webSitesi: yeniPlatformSite.trim(),
      });
      setYeniPlatformAd("");
      setYeniPlatformSite("");
      setMesaj({ metin: "Yeni bilet platformu eklendi.", tur: "basari" });
      await verileriYenile();
    } catch (err) {
      setMesaj({
        metin: err instanceof ApiHatasi ? err.message : "Platform eklenemedi.",
        tur: "hata",
      });
    }
  }

  if (yukleniyor && etkinlikler.length === 0) {
    return (
      <div className="durum-kutusu" role="status">
        Yönetim paneli yükleniyor...
      </div>
    );
  }

  return (
    <div className="sayfa-yigin">
      <header className="sayfa-baslik">
        <h1>Yönetim Paneli</h1>
        <p>Etkinlikleri, platform bilet fiyatlarını ve sistem tanımlarını yönetin.</p>
      </header>

      {mesaj && (
        <div
          className={`bildirim ${
            mesaj.tur === "hata" ? "bildirim-hata" : "bildirim-bilgi"
          }`}
          role="alert"
        >
          {mesaj.metin}
        </div>
      )}

      <div className="yonetim-iki-sutun">
        <section className="panel-karti">
          <h2>Yeni Etkinlik Ekle</h2>
          <form onSubmit={yeniEtkinlikKaydet} className="form-izgara">
            <label className="form-alan">
              <span>Etkinlik Başlığı</span>
              <input
                type="text"
                required
                minLength={3}
                value={baslik}
                onChange={(e) => setBaslik(e.target.value)}
                placeholder="Ör: Sıla — Trabzon Konseri"
              />
            </label>

            <label className="form-alan">
              <span>Mekân</span>
              <input
                type="text"
                required
                minLength={2}
                value={mekan}
                onChange={(e) => setMekan(e.target.value)}
                placeholder="Ör: KTÜ Atatürk Kültür Merkezi"
              />
            </label>

            <div className="form-ikili">
              <label className="form-alan">
                <span>İl</span>
                <select value={ilId} onChange={(e) => setIlId(e.target.value)} required>
                  {iller.map((il) => (
                    <option key={il.id} value={String(il.id)}>
                      {il.ad}
                    </option>
                  ))}
                </select>
              </label>

              <label className="form-alan">
                <span>Kategori</span>
                <select
                  value={kategoriId}
                  onChange={(e) => setKategoriId(e.target.value)}
                  required
                >
                  {kategoriler.map((k) => (
                    <option key={k.id} value={String(k.id)}>
                      {k.ad}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <label className="form-alan">
              <span>Tarih ve Saat</span>
              <input
                type="datetime-local"
                required
                value={tarih}
                onChange={(e) => setTarih(e.target.value)}
              />
            </label>

            <label className="form-alan">
              <span>Açıklama (isteğe bağlı)</span>
              <textarea
                rows={2}
                value={aciklama}
                onChange={(e) => setAciklama(e.target.value)}
                placeholder="Etkinlik hakkında kısa bilgi..."
              />
            </label>

            <button type="submit" className="dugme dugme-birincil">
              Etkinliği Oluştur
            </button>
          </form>
        </section>

        <section className="panel-karti">
          <h2>Etkinliğe Platform Fiyatı Ekle</h2>
          <form onSubmit={yeniFiyatKaydet} className="form-izgara">
            <label className="form-alan">
              <span>Etkinlik Seçin</span>
              <select
                value={fiyatEtkinlikId}
                onChange={(e) => void seciliEtkinlikDegistir(e.target.value)}
                required
              >
                {etkinlikler.map((etk) => (
                  <option key={etk.id} value={String(etk.id)}>
                    {etk.baslik} ({etk.il.ad})
                  </option>
                ))}
              </select>
            </label>

            <div className="form-ikili">
              <label className="form-alan">
                <span>Platform</span>
                <select
                  value={platformId}
                  onChange={(e) => setPlatformId(e.target.value)}
                  required
                >
                  {platformlar.map((p) => (
                    <option key={p.id} value={String(p.id)}>
                      {p.ad}
                    </option>
                  ))}
                </select>
              </label>

              <label className="form-alan">
                <span>Fiyat (₺)</span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  required
                  value={fiyat}
                  onChange={(e) => setFiyat(e.target.value)}
                  placeholder="750.00"
                />
              </label>
            </div>

            <div className="form-ikili">
              <label className="form-alan">
                <span>Bilet Türü</span>
                <input
                  type="text"
                  required
                  minLength={2}
                  value={biletTuru}
                  onChange={(e) => setBiletTuru(e.target.value)}
                />
              </label>

              <label className="form-alan">
                <span>Satış Bağlantısı (isteğe bağlı)</span>
                <input
                  type="url"
                  value={satisUrl}
                  onChange={(e) => setSatisUrl(e.target.value)}
                  placeholder="https://..."
                />
              </label>
            </div>

            <label className="onay-satiri">
              <input
                type="checkbox"
                checked={stoktaVar}
                onChange={(e) => setStoktaVar(e.target.checked)}
              />
              <span>Bilet satışta (stokta var)</span>
            </label>

            <button type="submit" className="dugme dugme-birincil">
              Platform Fiyatını Kaydet
            </button>
          </form>

          {seciliDetay && (
            <div className="mevcut-fiyatlar-kutusu">
              <div className="mevcut-fiyatlar-ust">
                <strong>{seciliDetay.baslik} — Kayıtlı Fiyatlar</strong>
                <Link to={`/etkinlikler/${seciliDetay.id}`}>Sayfayı Gör ↗</Link>
              </div>
              {seciliDetay.biletFiyatlari.length === 0 ? (
                <p className="bos-not">Henüz fiyat girilmemiş.</p>
              ) : (
                <ul className="mini-liste">
                  {seciliDetay.biletFiyatlari.map((bf) => (
                    <li key={bf.id}>
                      <span>
                        <strong>{bf.platform.ad}</strong> ({bf.biletTuru}) —{" "}
                        {fiyatBicimle(bf.fiyat)}
                      </span>
                      <button
                        type="button"
                        onClick={() => void fiyatKaydiSil(bf.id)}
                        className="dugme dugme-tehlike dugme-kucuk"
                      >
                        Sil
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}
        </section>
      </div>

      <section className="yonetim-uc-sutun">
        <form onSubmit={hizliIlKaydet} className="panel-karti form-izgara">
          <h3>Yeni İl Tanımla</h3>
          <input
            type="text"
            required
            minLength={2}
            value={yeniIlAd}
            onChange={(e) => setYeniIlAd(e.target.value)}
            placeholder="İl adı (Ör: Eskişehir)"
          />
          <input
            type="number"
            required
            min={1}
            max={81}
            value={yeniPlaka}
            onChange={(e) => setYeniPlaka(e.target.value)}
            placeholder="Plaka kodu (1-81)"
          />
          <button type="submit" className="dugme dugme-ikincil">
            İl Ekle
          </button>
        </form>

        <form onSubmit={hizliKategoriKaydet} className="panel-karti form-izgara">
          <h3>Yeni Kategori Tanımla</h3>
          <input
            type="text"
            required
            minLength={2}
            value={yeniKategoriAd}
            onChange={(e) => setYeniKategoriAd(e.target.value)}
            placeholder="Kategori adı (Ör: Bale)"
          />
          <button type="submit" className="dugme dugme-ikincil">
            Kategori Ekle
          </button>
        </form>

        <form onSubmit={hizliPlatformKaydet} className="panel-karti form-izgara">
          <h3>Yeni Platform Tanımla</h3>
          <input
            type="text"
            required
            minLength={2}
            value={yeniPlatformAd}
            onChange={(e) => setYeniPlatformAd(e.target.value)}
            placeholder="Platform adı"
          />
          <input
            type="url"
            required
            value={yeniPlatformSite}
            onChange={(e) => setYeniPlatformSite(e.target.value)}
            placeholder="https://..."
          />
          <button type="submit" className="dugme dugme-ikincil">
            Platform Ekle
          </button>
        </form>
      </section>

      <section className="panel-karti">
        <h2>Kayıtlı Etkinlikler ({etkinlikler.length})</h2>
        <div className="tablo-sarmal">
          <table className="fiyat-tablosu">
            <thead>
              <tr>
                <th>Başlık</th>
                <th>İl / Kategori</th>
                <th>Tarih</th>
                <th>En Düşük Fiyat</th>
                <th>İşlem</th>
              </tr>
            </thead>
            <tbody>
              {etkinlikler.map((etk) => (
                <tr key={etk.id}>
                  <td>
                    <Link to={`/etkinlikler/${etk.id}`}>
                      <strong>{etk.baslik}</strong>
                    </Link>
                  </td>
                  <td>
                    {etk.il.ad} / {etk.kategori.ad}
                  </td>
                  <td>{tarihBicimle(etk.tarih)}</td>
                  <td className="tablo-fiyat">{fiyatBicimle(etk.enDusukFiyat)}</td>
                  <td>
                    <button
                      type="button"
                      onClick={() => void mevcutEtkinligiSil(etk.id)}
                      className="dugme dugme-tehlike dugme-kucuk"
                    >
                      Sil
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}