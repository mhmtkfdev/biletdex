import { useCallback, useEffect, useState, type ReactNode } from "react";
import {
  girisYap,
  profilimiGetir,
  tokenAl,
  tokenKaydet,
  tokenSil,
} from "../api/istemci";
import type { Kullanici } from "../tipler";
import { AuthBaglami } from "./authBaglam";

export function AuthSaglayici({ children }: { children: ReactNode }) {
  const [kullanici, setKullanici] = useState<Kullanici | null>(null);
  const [yukleniyor, setYukleniyor] = useState<boolean>(() => Boolean(tokenAl()));

  useEffect(() => {
    const mevcutToken = tokenAl();
    if (!mevcutToken) {
      return;
    }

    let iptalEdildi = false;
    profilimiGetir()
      .then((profil) => {
        if (!iptalEdildi) {
          setKullanici(profil);
        }
      })
      .catch(() => {
        if (!iptalEdildi) {
          tokenSil();
          setKullanici(null);
        }
      })
      .finally(() => {
        if (!iptalEdildi) {
          setYukleniyor(false);
        }
      });

    return () => {
      iptalEdildi = true;
    };
  }, []);

  const oturumAc = useCallback(async (eposta: string, sifre: string): Promise<Kullanici> => {
    const yanit = await girisYap(eposta, sifre);
    tokenKaydet(yanit.access_token);
    const profil = await profilimiGetir();
    setKullanici(profil);
    return profil;
  }, []);

  const oturumKapat = useCallback(() => {
    tokenSil();
    setKullanici(null);
  }, []);

  return (
    <AuthBaglami.Provider value={{ kullanici, yukleniyor, oturumAc, oturumKapat }}>
      {children}
    </AuthBaglami.Provider>
  );
}