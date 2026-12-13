from email.policy import default
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import (
    DateTime,
    CheckConstraint,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint, Nullable
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from veritabani import Base

def simdi_utc() -> datetime:
    return datetime.now(timezone.utc)

class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key = True)
    ad_soyad: Mapped[str] = mapped_column(String(100), nullable = False)
    eposta: Mapped[str] = mapped_column(String(255), unique= True, index= True, nullable= False)
    sifre_ozet: Mapped[str] = mapped_column(String(20), default="uye", nullable=False)
    olusturulma_tarihi: Mapped[datetime] = mapped_column()