import { useState, type FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { ApiHatasi, kayitOl } from "../api/istemci";
import { useAuth } from "../baglam/authBaglam";

export function KayitSayfasi() {
  const { oturumAc } = useAuth();
  const yonlendir = useNavigate();

  const [adSoyad, setAdSoyad] = useState("");
  const [eposta, setEposta] = useState("");
  const [sifre, setSifre] = useState("");
  const [hata, setHata] = useState<string | null>(null);
  const [gonderiliyor, setGonderiliyor] = useState(false);

  async function formGonder(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setHata(null);

    if (adSoyad.trim().length < 2) {
      setHata("Ad soyad en az 2 karakter olmalıdır.");
      return;
    }
    if (sifre.length < 6) {
      setHata("Şifre en az 6 karakter olmalıdır.");
      return;
    }

    setGonderiliyor(true);
    try {
      await kayitOl({
        adSoyad: adSoyad.trim(),
        eposta: eposta.trim(),
        sifre,
      });
      await oturumAc(eposta.trim(), sifre);
      yonlendir("/");
    } catch (err) {
      setHata(err instanceof ApiHatasi ? err.message : "Kayıt oluşturulamadı.");
    } finally {
      setGonderiliyor(false);
    }
  }

  return (
    <section className="kimlik-kapsayici">
      <div className="kimlik-karti">
        <h1>Yeni Hesap Oluştur</h1>
        <p className="alt-aciklama">
          En uygun bilet fiyatlarını takip etmek ve favori listenizi oluşturmak için kaydolun.
        </p>

        {hata && (
          <div className="bildirim bildirim-hata" role="alert">
            {hata}
          </div>
        )}

        <form onSubmit={formGonder} className="form-izgara">
          <label className="form-alan">
            <span>Ad Soyad</span>
            <input
              type="text"
              required
              minLength={2}
              value={adSoyad}
              onChange={(e) => setAdSoyad(e.target.value)}
              placeholder="Adınız Soyadınız"
            />
          </label>

          <label className="form-alan">
            <span>E-posta Adresi</span>
            <input
              type="email"
              required
              value={eposta}
              onChange={(e) => setEposta(e.target.value)}
              placeholder="ornek@eposta.com"
            />
          </label>

          <label className="form-alan">
            <span>Şifre (en az 6 karakter)</span>
            <input
              type="password"
              required
              minLength={6}
              value={sifre}
              onChange={(e) => setSifre(e.target.value)}
              placeholder="••••••"
            />
          </label>

          <button
            type="submit"
            disabled={gonderiliyor}
            className="dugme dugme-birincil tam-genislik"
          >
            {gonderiliyor ? "Kayıt yapılıyor..." : "Üye Ol"}
          </button>
        </form>

        <p className="kimlik-alt-baglanti">
          Zaten üye misiniz? <Link to="/giris">Giriş Yapın</Link>
        </p>
      </div>
    </section>
  );
}