import type {
  BiletFiyati,
  EtkinlikDetay,
  EtkinlikFiltre,
  FavoriEtkinlik,
  FavoriKategori,
  Il,
  Kategori,
  Kullanici,
  Platform,
  SayfaliEtkinlikSonucu,
  TokenYanit,
} from "../tipler";

const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8001";
const TOKEN_ANAHTARI = "biletdex_token";

export function tokenAl(): string | null {
  return localStorage.getItem(TOKEN_ANAHTARI);
}

export function tokenKaydet(token: string): void {
  localStorage.setItem(TOKEN_ANAHTARI, token);
}

export function tokenSil(): void {
  localStorage.removeItem(TOKEN_ANAHTARI);
}

export class ApiHatasi extends Error {
  durumKodu: number;

  constructor(mesaj: string, durumKodu: number) {
    super(mesaj);
    this.name = "ApiHatasi";
    this.durumKodu = durumKodu;
  }
}

async function hataFirlat(yanit: Response): Promise<never> {
  let mesaj = `İstek başarısız oldu (${yanit.status})`;
  try {
    const govde: unknown = await yanit.json();
    if (
      typeof govde === "object" &&
      govde !== null &&
      "detail" in govde &&
      typeof (govde as { detail: unknown }).detail === "string"
    ) {
      mesaj = (govde as { detail: string }).detail;
    }
  } catch {
    // JSON olmayan hata yanıtlarında varsayılan mesaj korunur
  }
  throw new ApiHatasi(mesaj, yanit.status);
}

async function istekGonder<T>(yol: string, secenekler: RequestInit = {}): Promise<T> {
  const token = tokenAl();
  const basliklar = new Headers(secenekler.headers);

  if (!(secenekler.body instanceof URLSearchParams) && !basliklar.has("Content-Type")) {
    basliklar.set("Content-Type", "application/json");
  }
  if (token) {
    basliklar.set("Authorization", `Bearer ${token}`);
  }

  const yanit = await fetch(`${API_URL}${yol}`, {
    ...secenekler,
    headers: basliklar,
  });

  if (!yanit.ok) {
    await hataFirlat(yanit);
  }

  if (yanit.status === 204) {
    return undefined as T;
  }
  return (await yanit.json()) as T;
}

// --- Kimlik Doğrulama ---
export function kayitOl(veri: {
  adSoyad: string;
  eposta: string;
  sifre: string;
}): Promise<Kullanici> {
  return istekGonder<Kullanici>("/auth/kayit", {
    method: "POST",
    body: JSON.stringify(veri),
  });
}

export function girisYap(eposta: string, sifre: string): Promise<TokenYanit> {
  const form = new URLSearchParams({ username: eposta, password: sifre });
  return istekGonder<TokenYanit>("/auth/token", {
    method: "POST",
    body: form,
  });
}

export function profilimiGetir(): Promise<Kullanici> {
  return istekGonder<Kullanici>("/auth/ben");
}

// --- Sabit Tanımlar ---
export const illeriGetir = (): Promise<Il[]> => istekGonder<Il[]>("/iller");
export const kategorileriGetir = (): Promise<Kategori[]> =>
  istekGonder<Kategori[]>("/kategoriler");
export const platformlariGetir = (): Promise<Platform[]> =>
  istekGonder<Platform[]>("/platformlar");

export const ilEkle = (veri: { ad: string; plakaKodu: number }): Promise<Il> =>
  istekGonder<Il>("/iller", { method: "POST", body: JSON.stringify(veri) });

export const kategoriEkle = (veri: {
  ad: string;
  aciklama?: string;
}): Promise<Kategori> =>
  istekGonder<Kategori>("/kategoriler", { method: "POST", body: JSON.stringify(veri) });

export const platformEkle = (veri: {
  ad: string;
  webSitesi: string;
}): Promise<Platform> =>
  istekGonder<Platform>("/platformlar", { method: "POST", body: JSON.stringify(veri) });

// --- Etkinlikler ve Bilet Fiyatları ---
export async function etkinlikleriGetir(
  filtre: EtkinlikFiltre = {},
  signal?: AbortSignal,
): Promise<SayfaliEtkinlikSonucu> {
  const params = new URLSearchParams();
  if (filtre.ilId) params.set("il_id", filtre.ilId);
  if (filtre.kategoriId) params.set("kategori_id", filtre.kategoriId);
  if (filtre.arama?.trim()) params.set("arama", filtre.arama.trim());
  if (filtre.siralama) params.set("siralama", filtre.siralama);
  params.set("sayfa", String(filtre.sayfa ?? 1));
  params.set("boyut", String(filtre.boyut ?? 12));

  const yanit = await fetch(`${API_URL}/etkinlikler?${params.toString()}`, { signal });
  if (!yanit.ok) {
    await hataFirlat(yanit);
  }
  const toplamKayit = Number(yanit.headers.get("X-Toplam-Kayit") ?? "0");
  const veriler = (await yanit.json()) as SayfaliEtkinlikSonucu["veriler"];
  return { veriler, toplamKayit };
}

export const etkinlikDetayGetir = (id: number): Promise<EtkinlikDetay> =>
  istekGonder<EtkinlikDetay>(`/etkinlikler/${id}`);

export const etkinlikOlustur = (veri: {
  baslik: string;
  aciklama?: string;
  mekan: string;
  tarih: string;
  afisUrl?: string;
  ilId: number;
  kategoriId: number;
}): Promise<EtkinlikDetay> =>
  istekGonder<EtkinlikDetay>("/etkinlikler", {
    method: "POST",
    body: JSON.stringify(veri),
  });

export const etkinlikSil = (id: number): Promise<void> =>
  istekGonder<void>(`/etkinlikler/${id}`, { method: "DELETE" });

export const biletFiyatiEkle = (
  etkinlikId: number,
  veri: {
    platformId: number;
    fiyat: number;
    biletTuru: string;
    satisUrl?: string;
    stoktaVar: boolean;
  },
): Promise<BiletFiyati> =>
  istekGonder<BiletFiyati>(`/etkinlikler/${etkinlikId}/fiyatlar`, {
    method: "POST",
    body: JSON.stringify(veri),
  });

export const biletFiyatiSil = (etkinlikId: number, fiyatId: number): Promise<void> =>
  istekGonder<void>(`/etkinlikler/${etkinlikId}/fiyatlar/${fiyatId}`, {
    method: "DELETE",
  });

// --- Favoriler ---
export const favoriEtkinlikleriGetir = (): Promise<FavoriEtkinlik[]> =>
  istekGonder<FavoriEtkinlik[]>("/favoriler/etkinlikler");

export const favoriEtkinlikEkle = (etkinlikId: number): Promise<FavoriEtkinlik> =>
  istekGonder<FavoriEtkinlik>("/favoriler/etkinlikler", {
    method: "POST",
    body: JSON.stringify({ etkinlikId }),
  });

export const favoriEtkinlikSil = (favoriId: number): Promise<void> =>
  istekGonder<void>(`/favoriler/etkinlikler/${favoriId}`, { method: "DELETE" });

export const favoriKategorileriGetir = (): Promise<FavoriKategori[]> =>
  istekGonder<FavoriKategori[]>("/favoriler/kategoriler");

export const favoriKategoriEkle = (kategoriId: number): Promise<FavoriKategori> =>
  istekGonder<FavoriKategori>("/favoriler/kategoriler", {
    method: "POST",
    body: JSON.stringify({ kategoriId }),
  });

export const favoriKategoriSil = (favoriId: number): Promise<void> =>
  istekGonder<void>(`/favoriler/kategoriler/${favoriId}`, { method: "DELETE" });