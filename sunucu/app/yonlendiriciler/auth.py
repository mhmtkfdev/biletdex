from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.guvenlik import (
    erisim_tokeni_olustur,
    mevcut_kullanici_getir,
    sifre_dogrula,
    sifre_ozetle,
)
from app.modeller import Kullanici
from app.semalar import KullaniciKayit, KullaniciYanit, TokenYanit
from app.veritabani import get_db

router = APIRouter(prefix="/auth", tags=["Kimlik Doğrulama"])


@router.post("/kayit", response_model=KullaniciYanit, status_code=status.HTTP_201_CREATED)
def kullanici_kayit(veri: KullaniciKayit, db: Session = Depends(get_db)) -> Kullanici:
    mevcut = db.scalar(select(Kullanici).where(Kullanici.eposta == veri.eposta.lower()))
    if mevcut is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu e-posta adresi zaten kayıtlı.",
        )

    yeni_kullanici = Kullanici(
        ad_soyad=veri.ad_soyad.strip(),
        eposta=veri.eposta.lower(),
        sifre_ozeti=sifre_ozetle(veri.sifre),
        rol="uye",
    )
    db.add(yeni_kullanici)
    db.commit()
    db.refresh(yeni_kullanici)
    return yeni_kullanici


@router.post("/token", response_model=TokenYanit)
def giris_yap(
    form_verisi: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
) -> TokenYanit:
    kullanici = db.scalar(
        select(Kullanici).where(Kullanici.eposta == form_verisi.username.lower())
    )
    if kullanici is None or not sifre_dogrula(form_verisi.password, kullanici.sifre_ozeti):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="E-posta veya şifre hatalı.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = erisim_tokeni_olustur(kullanici_id=kullanici.id, rol=kullanici.rol)
    return TokenYanit(access_token=token)


@router.get("/ben", response_model=KullaniciYanit)
def profilimi_getir(
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
) -> Kullanici:
    return kullanici