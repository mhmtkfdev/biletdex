from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.ayarlar import ayarlar
from app.modeller import Kullanici
from app.veritabani import get_db

oauth2_sema = OAuth2PasswordBearer(tokenUrl="/auth/token")

def sifre_ozetle(duz_sifre) -> str:
    salt = bcrypt.gensalt()
    ozet = bcrypt.hashpw(duz_sifre.encode("utf-8"), salt)
    return ozet.decode("utf-8")

def sifre_dogrula(duz_sifre: str, sifre_ozeti: str) -> bool:
    return bcrypt.checkpw(duz_sifre.encode("utf-8"), sifre_ozeti.encode("utf-8"))

def erisim_tokeni_olustur(kullanici_id: int, rol: str) -> str:
    bitis = datetime.now(timezone.utc) + timedelta(minutes=ayarlar.access_token_expire_minutes)
    veri = {
        "sub": str(kullanici_id),
        "rol": rol,
        "exp": bitis,
    }
    return jwt.encode(veri, ayarlar.secret_key, algorithm= ayarlar.algorithm)

def mevcut_kullanici_getir(
    token: str = Depends(oauth2_sema),
    db: Session = Depends(get_db),
) -> Kullanici:
    kimlik_hatasi = HTTPException(
        status_code = status.HTTP_401_UNAUTHORIZED,
        detail = "Kimlik doğrulama  başarısız veya oturum süresi dolmuş",
        headers = {"WWW-Authenticate": "Bearer"},
    )
    try:
        cozulen = jwt.decode(token, ayarlar.secret_key, algorithms=[ayarlar.algorithm])
        sub = cozulen.get("sub")
        if sub is None:
            raise kimlik_hatasi
        kullanici_id = int(sub)
    except (jwt.InvalidTokenError, ValueError):
        raise kimlik_hatasi

    kullanici = db.scalar(select(Kullanici).where(Kullanici.id == kullanici_id))
    if kullanici is None:
        raise kimlik_hatasi
    return kullanici

def yonetici_gerekli(
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    ) -> Kullanici:
    if kullanici.rol != "yonetici":
        raise HTTPException(
            status_code = status.HTTP_403_FORBIDDEN,
            detail= "Bu işlem için yönetici yetkisi gereklidir."
        )
    return kullanici