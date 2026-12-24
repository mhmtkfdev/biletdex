import { useState, type FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router";
import { ApiHatasi } from "../api/istemci";
import { useAuth } from "../baglam/authBaglam";

export function GirisSayfasi() {
  const { oturumAc } = useAuth();
  const yonlendir = useNavigate();
  const konum = useLocation();

  const [eposta, setEposta] = useState("");
  const [sifre, setSifre] = useState("");
  const [hata, setHata] = useState<string | null>(null);
  const [gonderiliyor, setGonderiliyor] = useState(false);

  const hedefYol =
    (konum.state as { nereden?: string } | null)?.nereden ?? "/";

  async function formGonder(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setHata(null);
    setGonderiliyor(true);
    try {
      await oturumAc(eposta.trim(), sifre);
      yonlendir(hedefYol, { replace: true });
    } catch (err) {
      setHata(err instanceof ApiHatasi ? err.message : "Giriş yapılamadı.");
    } finally {
      setGonderiliyor(false);
    }
  }

  function demoHesapDoldur(demoEposta: string, demoSifre: string) {
    setEposta(demoEposta);
    setSifre(demoSifre);
    setHata(null);
  }

  return (
    <section className="kimlik-kapsayici">
      <div className="kimlik-karti">
        <h1>Giriş Yap</h1>
        <p className="alt-aciklama">
          Etkinlik ve kategorileri favorilerinize eklemek için oturum açın.
        </p>

        {hata && (
          <div className="bildirim bildirim-hata" role="alert">
            {hata}
          </div>
        )}

        <form onSubmit={formGonder} className="form-izgara">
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
            <span>Şifre</span>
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
            {gonderiliyor ? "Giriş yapılıyor..." : "Giriş Yap"}
          </button>
        </form>

        <div className="demo-kutusu">
          <span>Hızlı Demo Hesapları:</span>
          <div className="demo-dugmeler">
            <button
              type="button"
              className="dugme dugme-ikincil dugme-kucuk"
              onClick={() => demoHesapDoldur("uye@biletdex.com", "Uye123!")}
            >
              Üye Doldur
            </button>
            <button
              type="button"
              className="dugme dugme-ikincil dugme-kucuk"
              onClick={() =>
                demoHesapDoldur("yonetici@biletdex.com", "Yonetici123!")
              }
            >
              Yönetici Doldur
            </button>
          </div>
        </div>

        <p className="kimlik-alt-baglanti">
          Henüz hesabınız yok mu? <Link to="/kayit">Hemen Üye Olun</Link>
        </p>
      </div>
    </section>
  );
}