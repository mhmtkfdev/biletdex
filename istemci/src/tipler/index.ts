export type Rol = "uye" | "yonetici";

export type SiralamaTuru =
  | "fiyat_artan"
  | "fiyat_azalan"
  | "tarih_yaklasan"
  | "yeni_eklenen";

export interface Kullanici {
  id: number;
  adSoyad: string;
  eposta: string;
  rol: Rol;
  olusturulmaTarihi: string;
}

export interface TokenYanit {
  access_token: string;
  token_type: string;
}

export interface Il {
  id: number;
  ad: string;
  plakaKodu: number;
}

export interface Kategori {
  id: number;
  ad: string;
  aciklama: string | null;
}

export interface Platform {
  id: number;
  ad: string;
  webSitesi: string;
}

export interface BiletFiyati {
  id: number;
  etkinlikId: number;
  platformId: number;
  fiyat: string;
  biletTuru: string;
  satisUrl: string | null;
  stoktaVar: boolean;
  platform: Platform;
}

export interface EtkinlikOzet {
  id: number;
  baslik: string;
  mekan: string;
  tarih: string;
  afisUrl: string | null;
  il: Il;
  kategori: Kategori;
  enDusukFiyat: string | null;
  platformSayisi: number;
}

export interface EtkinlikDetay extends EtkinlikOzet {
  aciklama: string | null;
  olusturulmaTarihi: string;
  biletFiyatlari: BiletFiyati[];
}

export interface FavoriEtkinlik {
  id: number;
  etkinlikId: number;
  eklenmeTarihi: string;
  etkinlik: EtkinlikOzet;
}

export interface FavoriKategori {
  id: number;
  kategoriId: number;
  eklenmeTarihi: string;
  kategori: Kategori;
}

export interface EtkinlikFiltre {
  ilId?: string;
  kategoriId?: string;
  arama?: string;
  siralama?: SiralamaTuru;
  sayfa?: number;
  boyut?: number;
}

export interface SayfaliEtkinlikSonucu {
  veriler: EtkinlikOzet[];
  toplamKayit: number;
}