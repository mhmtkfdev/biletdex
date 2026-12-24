import type { ReactNode } from "react";
import { Link, Navigate, useLocation } from "react-router";
import { useAuth } from "../baglam/authBaglam";
import type { Rol } from "../tipler";

interface KorunanSayfaProps {
  children: ReactNode;
  roller?: Rol[];
}

export function KorunanSayfa({ children, roller }: KorunanSayfaProps) {
  const { kullanici, yukleniyor } = useAuth();
  const konum = useLocation();

  if (yukleniyor) {
    return (
      <div className="durum-kutusu" role="status">
        Oturum doğrulanıyor...
      </div>
    );
  }

  if (!kullanici) {
    return <Navigate to="/giris" state={{ nereden: konum.pathname }} replace />;
  }

  if (roller && !roller.includes(kullanici.rol)) {
    return (
      <section className="durum-kutusu durum-hata" role="alert">
        <h2>Erişim Yetkiniz Yok (403)</h2>
        <p>Bu sayfayı görüntülemek için yönetici yetkisi gereklidir.</p>
        <Link to="/" className="dugme dugme-ikincil">
          Ana Sayfaya Dön
        </Link>
      </section>
    );
  }

  return <>{children}</>;
}