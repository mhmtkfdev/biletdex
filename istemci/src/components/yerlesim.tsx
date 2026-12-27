import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate } from "react-router";
import { kategorileriGetir } from "../api/istemci";
import { useAuth } from "../baglam/authBaglam";
import type { Kategori } from "../tipler";

type Tema = "acik" | "koyu";

function baslangicTemasiAl(): Tema {
  const kayitli = localStorage.getItem("biletdex_tema");
  if (kayitli === "acik" || kayitli === "koyu") {
    return kayitli;
  }
  return window.matchMedia("(prefers-color-scheme: dark)").matches
    ? "koyu"
    : "acik";
}

export function Yerlesim() {
  const { kullanici, oturumKapat } = useAuth();
  const yonlendir = useNavigate();
  const konum = useLocation();
  const [tema, setTema] = useState<Tema>(baslangicTemasiAl);
  const [kategoriler, setKategoriler] = useState<Kategori[]>([]);

  const aktifKategoriId =
    konum.pathname === "/"
      ? new URLSearchParams(konum.search).get("kategori")
      : null;

  useEffect(() => {
    document.documentElement.setAttribute("data-tema", tema);
    localStorage.setItem("biletdex_tema", tema);
  }, [tema]);

  useEffect(() => {
    kategorileriGetir()
      .then((liste) => setKategoriler(liste))
      .catch(() => setKategoriler([]));
  }, []);

  function temaDegistir() {
    setTema((onceki) => (onceki === "acik" ? "koyu" : "acik"));
  }

  function cikisIsle() {
    oturumKapat();
    yonlendir("/");
  }

  return (
    <div className="uygulama-kabugu">
      <header className="ust-cubuk">
        <div className="konteyner ust-cubuk-ic">
          <Link to="/" className="marka">
            <span className="marka-ikon" aria-hidden="true">🎟️</span>
            <span>
              Bilet<strong>dex</strong>
            </span>
          </Link>

          <nav className="ana-menu" aria-label="Ana menü">
            <Link
              to="/"
              className={
                konum.pathname === "/" && !aktifKategoriId ? "active" : undefined
              }
            >
              Etkinlikler
            </Link>

            {kategoriler.map((kat) => (
              <Link
                key={kat.id}
                to={`/?kategori=${kat.id}`}
                className={
                  aktifKategoriId === String(kat.id) ? "active" : undefined
                }
              >
                {kat.ad}
              </Link>
            ))}

            {kullanici && <NavLink to="/favorilerim">Favorilerim</NavLink>}
            {kullanici?.rol === "yonetici" && (
              <NavLink to="/yonetim">Yönetim Paneli</NavLink>
            )}
          </nav>

          <div className="kullanici-alani">
            <button
              type="button"
              onClick={temaDegistir}
              className="dugme dugme-ikincil dugme-kucuk"
              aria-label={tema === "acik" ? "Karanlık temaya geç" : "Açık temaya geç"}
              title={tema === "acik" ? "Karanlık temaya geç" : "Açık temaya geç"}
            >
              {tema === "acik" ? "🌙 Koyu" : "☀️ Açık"}
            </button>

            {kullanici ? (
              <>
                <span className="kullanici-etiket">
                  {kullanici.adSoyad}
                  <small className={`rol-rozet rol-${kullanici.rol}`}>
                    {kullanici.rol === "yonetici" ? "Yönetici" : "Üye"}
                  </small>
                </span>
                <button
                  type="button"
                  onClick={cikisIsle}
                  className="dugme dugme-hayalet"
                >
                  Çıkış Yap
                </button>
              </>
            ) : (
              <>
                <Link to="/giris" className="dugme dugme-hayalet">
                  Giriş Yap
                </Link>
                <Link to="/kayit" className="dugme dugme-birincil">
                  Üye Ol
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      <main className="ana-icerik konteyner">
        <Outlet />
      </main>

      <footer className="alt-bilgi">
        <div className="konteyner">
          <p>Biletdex — Konser, Tiyatro ve Sahne Etkinlikleri Bilet Fiyat Karşılaştırma Platformu</p>
        </div>
      </footer>
    </div>
  );
}