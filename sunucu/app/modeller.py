from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    DateTime,
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.veritabani import Base

def simdi_utc() -> datetime:
    return datetime.now(timezone.utc)

class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key = True)
    ad_soyad: Mapped[str] = mapped_column(String(100), nullable = False)
    eposta: Mapped[str] = mapped_column(String(255), unique= True, index= True, nullable= False)
    sifre_ozeti: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[str] = mapped_column(String(20), default="uye", nullable=False)
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi_utc)

    favori_etkinlikler: Mapped[list["FavoriEtkinlik"]] = relationship(
        back_populates="kullanici", cascade="all, delete-orphan"
        )
    favori_kategoriler: Mapped[list["FavoriKategori"]] = relationship(
        back_populates="kullanici", cascade="all, delete-orphan"
    )

class Il(Base):
    __tablename__="iller"

    id: Mapped[int] = mapped_column(primary_key= True)
    ad: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    plaka_kodu: Mapped[int] = mapped_column(unique=True, nullable=False)

    etkinlikler: Mapped[list["Etkinlik"]] = relationship(back_populates="il")


class Kategori(Base):
    __tablename__ = "kategoriler"

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    aciklama: Mapped[str | None] = mapped_column(String(255), nullable=True)

    etkinlikler: Mapped[list["Etkinlik"]] = relationship(back_populates="kategori")


class Platform(Base):
    __tablename__ = "platformlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    ad: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    web_sitesi: Mapped[str] = mapped_column(String(255), nullable=False)

    bilet_fiyatlari: Mapped[list["BiletFiyati"]] = relationship(back_populates="platform")


class Etkinlik(Base):
    __tablename__ = "etkinlikler"

    id: Mapped[int] = mapped_column(primary_key=True)
    baslik: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    aciklama: Mapped[str | None] = mapped_column(Text, nullable=True)
    mekan: Mapped[str] = mapped_column(String(150), nullable=False)
    tarih: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    afis_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    il_id: Mapped[int] = mapped_column(ForeignKey("iller.id", ondelete="RESTRICT"), nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategoriler.id", ondelete="RESTRICT"), nullable=False
    )
    olusturulma_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi_utc)

    il: Mapped["Il"] = relationship(back_populates="etkinlikler")
    kategori: Mapped["Kategori"] = relationship(back_populates="etkinlikler")
    bilet_fiyatlari: Mapped[list["BiletFiyati"]] = relationship(
        back_populates="etkinlik", cascade="all, delete-orphan"
    )


class BiletFiyati(Base):
    __tablename__ = "bilet_fiyatlari"
    __table_args__ = (
        UniqueConstraint("etkinlik_id", "platform_id", name="uq_etkinlik_platform"),
        CheckConstraint("fiyat >= 0", name="ck_fiyat_negatif_olamaz"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    etkinlik_id: Mapped[int] = mapped_column(
        ForeignKey("etkinlikler.id", ondelete="CASCADE"), nullable=False
    )
    platform_id: Mapped[int] = mapped_column(
        ForeignKey("platformlar.id", ondelete="RESTRICT"), nullable=False
    )
    fiyat: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    bilet_turu: Mapped[str] = mapped_column(String(80), default="Genel Giriş", nullable=False)
    satis_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    stokta_var: Mapped[bool] = mapped_column(default=True, nullable=False)

    etkinlik: Mapped["Etkinlik"] = relationship(back_populates="bilet_fiyatlari")
    platform: Mapped["Platform"] = relationship(back_populates="bilet_fiyatlari")


class FavoriEtkinlik(Base):
    __tablename__ = "favori_etkinlikler"
    __table_args__ = (
        UniqueConstraint("kullanici_id", "etkinlik_id", name="uq_favori_kullanici_etkinlik"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.id", ondelete="CASCADE"), nullable=False
    )
    etkinlik_id: Mapped[int] = mapped_column(
        ForeignKey("etkinlikler.id", ondelete="CASCADE"), nullable=False
    )
    eklenme_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi_utc)

    kullanici: Mapped["Kullanici"] = relationship(back_populates="favori_etkinlikler")
    etkinlik: Mapped["Etkinlik"] = relationship()


class FavoriKategori(Base):
    __tablename__ = "favori_kategoriler"
    __table_args__ = (
        UniqueConstraint("kullanici_id", "kategori_id", name="uq_favori_kullanici_kategori"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    kullanici_id: Mapped[int] = mapped_column(
        ForeignKey("kullanicilar.id", ondelete="CASCADE"), nullable=False
    )
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategoriler.id", ondelete="CASCADE"), nullable=False
    )
    eklenme_tarihi: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=simdi_utc)

    kullanici: Mapped["Kullanici"] = relationship(back_populates="favori_kategoriler")
    kategori: Mapped["Kategori"] = relationship()