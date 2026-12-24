from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.guvenlik import mevcut_kullanici_getir
from app.modeller import Etkinlik, FavoriEtkinlik, FavoriKategori, Kategori, Kullanici
from app.semalar import (
    FavoriEtkinlikOlustur,
    FavoriEtkinlikYanit,
    FavoriKategoriOlustur,
    FavoriKategoriYanit,
)
from app.veritabani import get_db
from app.yonlendiriciler.etkinlikler import etkinlik_ozet_hazirla

router = APIRouter(prefix="/favoriler", tags=["Favoriler"])


def _favori_etkinlik_yukle(db: Session, favori_id: int) -> FavoriEtkinlik:
    sorgu = (
        select(FavoriEtkinlik)
        .options(
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.il),
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.kategori),
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.bilet_fiyatlari),
        )
        .where(FavoriEtkinlik.id == favori_id)
    )
    return db.scalar(sorgu)


def _favori_etkinlik_yanit_hazirla(fav: FavoriEtkinlik) -> FavoriEtkinlikYanit:
    return FavoriEtkinlikYanit(
        id=fav.id,
        etkinlik_id=fav.etkinlik_id,
        eklenme_tarihi=fav.eklenme_tarihi,
        etkinlik=etkinlik_ozet_hazirla(fav.etkinlik),
    )



@router.get("/etkinlikler", response_model=list[FavoriEtkinlikYanit])
def favori_etkinlikleri_listele(
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> list[FavoriEtkinlikYanit]:
    sorgu = (
        select(FavoriEtkinlik)
        .options(
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.il),
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.kategori),
            selectinload(FavoriEtkinlik.etkinlik).selectinload(Etkinlik.bilet_fiyatlari),
        )
        .where(FavoriEtkinlik.kullanici_id == kullanici.id)
        .order_by(FavoriEtkinlik.eklenme_tarihi.desc())
    )
    kayitlar = list(db.scalars(sorgu).all())
    return [_favori_etkinlik_yanit_hazirla(k) for k in kayitlar]


@router.post(
    "/etkinlikler",
    response_model=FavoriEtkinlikYanit,
    status_code=status.HTTP_201_CREATED,
)
def favori_etkinlik_ekle(
    veri: FavoriEtkinlikOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> FavoriEtkinlikYanit:
    if db.get(Etkinlik, veri.etkinlik_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")

    yeni_favori = FavoriEtkinlik(
        kullanici_id=kullanici.id,
        etkinlik_id=veri.etkinlik_id,
    )
    db.add(yeni_favori)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu etkinlik zaten favorilerinizde ekli.",
        )

    yuklenen = _favori_etkinlik_yukle(db, yeni_favori.id)
    return _favori_etkinlik_yanit_hazirla(yuklenen)


@router.delete("/etkinlikler/{favori_id}", status_code=status.HTTP_204_NO_CONTENT)
def favori_etkinlik_sil(
    favori_id: int,
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> Response:
    favori = db.get(FavoriEtkinlik, favori_id)
    if favori is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favori etkinlik kaydı bulunamadı.",
        )
    if favori.kullanici_id != kullanici.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Başka bir kullanıcının favori kaydını silemezsiniz.",
        )

    db.delete(favori)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/kategoriler", response_model=list[FavoriKategoriYanit])
def favori_kategorileri_listele(
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> list[FavoriKategori]:
    sorgu = (
        select(FavoriKategori)
        .options(selectinload(FavoriKategori.kategori))
        .where(FavoriKategori.kullanici_id == kullanici.id)
        .order_by(FavoriKategori.eklenme_tarihi.desc())
    )
    return list(db.scalars(sorgu).all())


@router.post(
    "/kategoriler",
    response_model=FavoriKategoriYanit,
    status_code=status.HTTP_201_CREATED,
)
def favori_kategori_ekle(
    veri: FavoriKategoriOlustur,
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> FavoriKategori:
    if db.get(Kategori, veri.kategori_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kategori bulunamadı.")

    yeni_favori = FavoriKategori(
        kullanici_id=kullanici.id,
        kategori_id=veri.kategori_id,
    )
    db.add(yeni_favori)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu kategori zaten favorilerinizde ekli.",
        )

    return db.scalar(
        select(FavoriKategori)
        .options(selectinload(FavoriKategori.kategori))
        .where(FavoriKategori.id == yeni_favori.id)
    )


@router.delete("/kategoriler/{favori_id}", status_code=status.HTTP_204_NO_CONTENT)
def favori_kategori_sil(
    favori_id: int,
    kullanici: Kullanici = Depends(mevcut_kullanici_getir),
    db: Session = Depends(get_db),
) -> Response:
    favori = db.get(FavoriKategori, favori_id)
    if favori is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Favori kategori kaydı bulunamadı.",
        )
    if favori.kullanici_id != kullanici.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Başka bir kullanıcının favori kaydını silemezsiniz.",
        )

    db.delete(favori)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)