import { createContext, useContext } from "react";
import type { Kullanici } from "../tipler";

export interface AuthBaglamDegeri {
  kullanici: Kullanici | null;
  yukleniyor: boolean;
  oturumAc: (eposta: string, sifre: string) => Promise<Kullanici>;
  oturumKapat: () => void;
}

export const AuthBaglami = createContext<AuthBaglamDegeri | null>(null);

export function useAuth(): AuthBaglamDegeri {
  const baglam = useContext(AuthBaglami);
  if (!baglam) {
    throw new Error("useAuth yalnızca AuthSaglayici içinde kullanılabilir.");
  }
  return baglam;
}