from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.guvenlik import yonetici_gerekli
from app.modeller import Il, Kategori, Kullanici, Platform
from app.semalar import (
    IlOlustur,
    IlYanit,
    KategoriOlustur,
    KategoriYanit,
    PlatformOlustur,
    PlatformYanit,
)
from app.veritabani import get_db

router = APIRouter(tags=["Tanımlar (İl, Kategori, Platform)"])


# ==================== İLLER ====================
@router.get("/iller", response_model=list[IlYanit])
def illeri_listele(db: Session = Depends(get_db)) -> list[Il]:
    return list(db.scalars(select(Il).order_by(Il.plaka_kodu)).all())


@router.post("/iller", response_model=IlYanit, status_code=status.HTTP_201_CREATED)
def il_olustur(
    veri: IlOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Il:
    yeni_il = Il(ad=veri.ad.strip(), plaka_kodu=veri.plaka_kodu)
    db.add(yeni_il)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu il adı veya plaka kodu zaten kayıtlı.",
        )
    db.refresh(yeni_il)
    return yeni_il


@router.put("/iller/{il_id}", response_model=IlYanit)
def il_guncelle(
    il_id: int,
    veri: IlOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Il:
    il = db.get(Il, il_id)
    if il is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İl bulunamadı.")

    il.ad = veri.ad.strip()
    il.plaka_kodu = veri.plaka_kodu
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu il adı veya plaka kodu başka bir kayıtta kullanılıyor.",
        )
    db.refresh(il)
    return il


@router.delete("/iller/{il_id}", status_code=status.HTTP_204_NO_CONTENT)
def il_sil(
    il_id: int,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Response:
    il = db.get(Il, il_id)
    if il is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="İl bulunamadı.")
    db.delete(il)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu ile bağlı etkinlikler bulunduğu için silinemez.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==================== KATEGORİLER ====================
@router.get("/kategoriler", response_model=list[KategoriYanit])
def kategorileri_listele(db: Session = Depends(get_db)) -> list[Kategori]:
    return list(db.scalars(select(Kategori).order_by(Kategori.ad)).all())


@router.post("/kategoriler", response_model=KategoriYanit, status_code=status.HTTP_201_CREATED)
def kategori_olustur(
    veri: KategoriOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Kategori:
    yeni_kategori = Kategori(ad=veri.ad.strip(), aciklama=veri.aciklama)
    db.add(yeni_kategori)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu kategori adı zaten kayıtlı.",
        )
    db.refresh(yeni_kategori)
    return yeni_kategori


@router.put("/kategoriler/{kategori_id}", response_model=KategoriYanit)
def kategori_guncelle(
    kategori_id: int,
    veri: KategoriOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Kategori:
    kategori = db.get(Kategori, kategori_id)
    if kategori is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kategori bulunamadı.")

    kategori.ad = veri.ad.strip()
    kategori.aciklama = veri.aciklama
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu kategori adı başka bir kayıtta kullanılıyor.",
        )
    db.refresh(kategori)
    return kategori


@router.delete("/kategoriler/{kategori_id}", status_code=status.HTTP_204_NO_CONTENT)
def kategori_sil(
    kategori_id: int,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Response:
    kategori = db.get(Kategori, kategori_id)
    if kategori is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kategori bulunamadı.")
    db.delete(kategori)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu kategoriye bağlı etkinlikler bulunduğu için silinemez.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ==================== PLATFORMLAR ====================
@router.get("/platformlar", response_model=list[PlatformYanit])
def platformlari_listele(db: Session = Depends(get_db)) -> list[Platform]:
    return list(db.scalars(select(Platform).order_by(Platform.ad)).all())


@router.post("/platformlar", response_model=PlatformYanit, status_code=status.HTTP_201_CREATED)
def platform_olustur(
    veri: PlatformOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Platform:
    yeni_platform = Platform(ad=veri.ad.strip(), web_sitesi=veri.web_sitesi.strip())
    db.add(yeni_platform)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu platform adı zaten kayıtlı.",
        )
    db.refresh(yeni_platform)
    return yeni_platform


@router.put("/platformlar/{platform_id}", response_model=PlatformYanit)
def platform_guncelle(
    platform_id: int,
    veri: PlatformOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Platform:
    platform = db.get(Platform, platform_id)
    if platform is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Platform bulunamadı.")

    platform.ad = veri.ad.strip()
    platform.web_sitesi = veri.web_sitesi.strip()
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu platform adı başka bir kayıtta kullanılıyor.",
        )
    db.refresh(platform)
    return platform


@router.delete("/platformlar/{platform_id}", status_code=status.HTTP_204_NO_CONTENT)
def platform_sil(
    platform_id: int,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Response:
    platform = db.get(Platform, platform_id)
    if platform is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Platform bulunamadı.")
    db.delete(platform)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu platforma bağlı bilet fiyatları bulunduğu için silinemez.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)