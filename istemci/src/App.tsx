import { BrowserRouter, Navigate, Route, Routes } from "react-router";
import { AuthSaglayici } from "./baglam/AuthProvider";
import { KorunanSayfa } from "./components/KorunanSayfa";
import { Yerlesim } from "./components/yerlesim";
import { AnaSayfa } from "./sayfalar/AnaSayfa";
import { EtkinlikDetaySayfasi } from "./sayfalar/EtkinlikDetaySayfasi";
import { FavorilerimSayfasi } from "./sayfalar/FavorilerimSayfasi";
import { GirisSayfasi } from "./sayfalar/GirisSayfasi";
import { KayitSayfasi } from "./sayfalar/KayitSayfasi";
import { YonetimSayfasi } from "./sayfalar/YonetimSayfasi";

export default function App() {
  return (
    <AuthSaglayici>
      <BrowserRouter>
        <Routes>
          <Route element={<Yerlesim />}>
            <Route path="/" element={<AnaSayfa />} />
            <Route path="/etkinlikler/:id" element={<EtkinlikDetaySayfasi />} />
            <Route path="/giris" element={<GirisSayfasi />} />
            <Route path="/kayit" element={<KayitSayfasi />} />
            <Route
              path="/favorilerim"
              element={
                <KorunanSayfa>
                  <FavorilerimSayfasi />
                </KorunanSayfa>
              }
            />
            <Route
              path="/yonetim"
              element={
                <KorunanSayfa roller={["yonetici"]}>
                  <YonetimSayfasi />
                </KorunanSayfa>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthSaglayici>
  );
}