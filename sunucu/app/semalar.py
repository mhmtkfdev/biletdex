from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel


class TemelSema(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


# --- Kimlik Doğrulama ve Kullanıcı Şemaları ---
class KullaniciKayit(TemelSema):
    ad_soyad: str = Field(..., min_length=2, max_length=100)
    eposta: EmailStr
    sifre: str = Field(..., min_length=6, max_length=100)


class KullaniciYanit(TemelSema):
    id: int
    ad_soyad: str
    eposta: EmailStr
    rol: str
    olusturulma_tarihi: datetime


class TokenYanit(BaseModel):
    # OAuth2 standardı (RFC 6749) ve Swagger /docs "Authorize" butonu gereği snake_case kalır
    access_token: str
    token_type: str = "bearer"


# --- İl Şemaları ---
class IlOlustur(TemelSema):
    ad: str = Field(..., min_length=2, max_length=80)
    plaka_kodu: int = Field(..., ge=1, le=81)


class IlYanit(TemelSema):
    id: int
    ad: str
    plaka_kodu: int


# --- Kategori Şemaları ---
class KategoriOlustur(TemelSema):
    ad: str = Field(..., min_length=2, max_length=80)
    aciklama: str | None = Field(default=None, max_length=255)


class KategoriYanit(TemelSema):
    id: int
    ad: str
    aciklama: str | None


# --- Platform Şemaları ---
class PlatformOlustur(TemelSema):
    ad: str = Field(..., min_length=2, max_length=80)
    web_sitesi: str = Field(..., min_length=5, max_length=255)


class PlatformYanit(TemelSema):
    id: int
    ad: str
    web_sitesi: str


# --- Bilet Fiyatı Şemaları ---
class BiletFiyatiOlustur(TemelSema):
    platform_id: int = Field(..., gt=0)
    fiyat: Decimal = Field(..., ge=0)
    bilet_turu: str = Field(default="Genel Giriş", min_length=2, max_length=80)
    satis_url: str | None = Field(default=None, max_length=500)
    stokta_var: bool = True


class BiletFiyatiGuncelle(TemelSema):
    fiyat: Decimal | None = Field(default=None, ge=0)
    bilet_turu: str | None = Field(default=None, min_length=2, max_length=80)
    satis_url: str | None = Field(default=None, max_length=500)
    stokta_var: bool | None = None


class BiletFiyatiYanit(TemelSema):
    id: int
    etkinlik_id: int
    platform_id: int
    fiyat: Decimal
    bilet_turu: str
    satis_url: str | None
    stokta_var: bool
    platform: PlatformYanit


# --- Etkinlik Şemaları ---
class EtkinlikOlustur(TemelSema):
    baslik: str = Field(..., min_length=3, max_length=200)
    aciklama: str | None = Field(default=None, max_length=3000)
    mekan: str = Field(..., min_length=2, max_length=150)
    tarih: datetime
    afis_url: str | None = Field(default=None, max_length=500)
    il_id: int = Field(..., gt=0)
    kategori_id: int = Field(..., gt=0)


class EtkinlikGuncelle(TemelSema):
    baslik: str | None = Field(default=None, min_length=3, max_length=200)
    aciklama: str | None = Field(default=None, max_length=3000)
    mekan: str | None = Field(default=None, min_length=2, max_length=150)
    tarih: datetime | None = None
    afis_url: str | None = Field(default=None, max_length=500)
    il_id: int | None = Field(default=None, gt=0)
    kategori_id: int | None = Field(default=None, gt=0)


class EtkinlikOzetYanit(TemelSema):
    id: int
    baslik: str
    mekan: str
    tarih: datetime
    afis_url: str | None
    il: IlYanit
    kategori: KategoriYanit
    en_dusuk_fiyat: Decimal | None = None
    platform_sayisi: int = 0


class EtkinlikDetayYanit(EtkinlikOzetYanit):
    aciklama: str | None
    olusturulma_tarihi: datetime
    bilet_fiyatlari: list[BiletFiyatiYanit] = []


# --- Favori Şemaları ---
class FavoriEtkinlikOlustur(TemelSema):
    etkinlik_id: int = Field(..., gt=0)


class FavoriEtkinlikYanit(TemelSema):
    id: int
    etkinlik_id: int
    eklenme_tarihi: datetime
    etkinlik: EtkinlikOzetYanit


class FavoriKategoriOlustur(TemelSema):
    kategori_id: int = Field(..., gt=0)


class FavoriKategoriYanit(TemelSema):
    id: int
    kategori_id: int
    eklenme_tarihi: datetime
    kategori: KategoriYanit