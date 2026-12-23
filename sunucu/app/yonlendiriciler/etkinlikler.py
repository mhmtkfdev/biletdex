from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import case, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.guvenlik import yonetici_gerekli
from app.modeller import BiletFiyati, Etkinlik, Il, Kategori, Kullanici, Platform
from app.semalar import (
    BiletFiyatiGuncelle,
    BiletFiyatiOlustur,
    BiletFiyatiYanit,
    EtkinlikGuncelle,
    EtkinlikDetayYanit,
    EtkinlikOlustur,
    EtkinlikOzetYanit,
    IlYanit,
    IlOlustur,
    KategoriYanit
)

from app.veritabani import get_db

router = APIRouter(prefix="/etkinlikler", tags=["Etkinlikler ve Fiyat Karşılaştırma"])

SiralamaTuru = Literal["fiyat_artan", "fiyat_azalan", "tarih_yaklasan", "yeni_eklenen"]

def etkinlik_ozet_hazirla(etkinlik: Etkinlik) -> EtkinlikOzetYanit:
    stoktaki_fiyatlar = [bf.fiyat for bf in etkinlik.bilet_fiyatlari if bf.stokta_var]
    en_dusuk = min(stoktaki_fiyatlar) if stoktaki_fiyatlar else None
    return EtkinlikOzetYanit(
        id=etkinlik.id,
        baslik=etkinlik.baslik,
        mekan=etkinlik.mekan,
        tarih=etkinlik.tarih,
        afis_url=etkinlik.afis_url,
        il=IlYanit.model_validate(etkinlik.il),
        kategori=KategoriYanit.model_validate(etkinlik.kategori),
        en_dusuk_fiyat=en_dusuk,
        platform_sayisi=len(etkinlik.bilet_fiyatlari),
    )


def etkinlik_detay_hazirla(etkinlik: Etkinlik) -> EtkinlikDetayYanit:
    ozet = etkinlik_ozet_hazirla(etkinlik)
    sirali_fiyatlar = sorted(
        etkinlik.bilet_fiyatlari,
        key=lambda bf: (not bf.stokta_var, bf.fiyat),
    )
    return EtkinlikDetayYanit(
        **ozet.model_dump(),
        aciklama=etkinlik.aciklama,
        olusturulma_tarihi=etkinlik.olusturulma_tarihi,
        bilet_fiyatlari=[BiletFiyatiYanit.model_validate(bf) for bf in sirali_fiyatlar],
    )


def _etkinlik_yukle_veya_404(db: Session, etkinlik_id: int) -> Etkinlik:
    sorgu = (
        select(Etkinlik)
        .options(
            selectinload(Etkinlik.il),
            selectinload(Etkinlik.kategori),
            selectinload(Etkinlik.bilet_fiyatlari).selectinload(BiletFiyati.platform),
        )
        .where(Etkinlik.id == etkinlik_id)
    )
    etkinlik = db.scalar(sorgu)
    if etkinlik is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")
    return etkinlik



@router.get("", response_model=list[EtkinlikOzetYanit])
def etkinlikleri_listele(
    response: Response,
    il_id: int | None = Query(default=None, gt=0),
    kategori_id: int | None = Query(default=None, gt=0),
    arama: str | None = Query(default=None, max_length=100),
    siralama: SiralamaTuru = Query(default="fiyat_artan"),
    sayfa: int = Query(default=1, ge=1),
    boyut: int = Query(default=12, ge=1, le=50),
    db: Session = Depends(get_db),
) -> list[EtkinlikOzetYanit]:
    kosullar = []
    if il_id is not None:
        kosullar.append(Etkinlik.il_id == il_id)
    if kategori_id is not None:
        kosullar.append(Etkinlik.kategori_id == kategori_id)
    if arama and arama.strip():
        kalip = f"%{arama.strip()}%"
        kosullar.append(or_(Etkinlik.baslik.ilike(kalip), Etkinlik.mekan.ilike(kalip)))

    toplam_sorgu = select(func.count(Etkinlik.id)).where(*kosullar)
    toplam_kayit = db.scalar(toplam_sorgu) or 0
    response.headers["X-Toplam-Kayit"] = str(toplam_kayit)

    fiyat_alt = (
        select(
            BiletFiyati.etkinlik_id.label("etkinlik_id"),
            func.min(
                case((BiletFiyati.stokta_var.is_(True), BiletFiyati.fiyat), else_=None)
            ).label("en_dusuk_fiyat"),
        )
        .group_by(BiletFiyati.etkinlik_id)
        .subquery()
    )

    sorgu = (
        select(Etkinlik)
        .outerjoin(fiyat_alt, Etkinlik.id == fiyat_alt.c.etkinlik_id)
        .options(
            selectinload(Etkinlik.il),
            selectinload(Etkinlik.kategori),
            selectinload(Etkinlik.bilet_fiyatlari),
        )
        .where(*kosullar)
    )

    fiyat_bos_mu = case((fiyat_alt.c.en_dusuk_fiyat.is_(None), 1), else_=0)
    if siralama == "fiyat_artan":
        sorgu = sorgu.order_by(fiyat_bos_mu.asc(), fiyat_alt.c.en_dusuk_fiyat.asc(), Etkinlik.tarih.asc())
    elif siralama == "fiyat_azalan":
        sorgu = sorgu.order_by(fiyat_bos_mu.asc(), fiyat_alt.c.en_dusuk_fiyat.desc(), Etkinlik.tarih.asc())
    elif siralama == "tarih_yaklasan":
        sorgu = sorgu.order_by(Etkinlik.tarih.asc())
    else:
        sorgu = sorgu.order_by(Etkinlik.id.desc())

    atla = (sayfa - 1) * boyut
    etkinlikler = list(db.scalars(sorgu.offset(atla).limit(boyut)).all())
    return [etkinlik_ozet_hazirla(e) for e in etkinlikler]


@router.get("/{etkinlik_id}", response_model=EtkinlikDetayYanit)
def etkinlik_detay_getir(etkinlik_id: int, db: Session = Depends(get_db)) -> EtkinlikDetayYanit:
    etkinlik = _etkinlik_yukle_veya_404(db, etkinlik_id)
    return etkinlik_detay_hazirla(etkinlik)



@router.post("", response_model=EtkinlikDetayYanit, status_code=status.HTTP_201_CREATED)
def etkinlik_olustur(
    veri: EtkinlikOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> EtkinlikDetayYanit:
    if db.get(Il, veri.il_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seçilen il bulunamadı.")
    if db.get(Kategori, veri.kategori_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seçilen kategori bulunamadı.")

    yeni = Etkinlik(
        baslik=veri.baslik.strip(),
        aciklama=veri.aciklama,
        mekan=veri.mekan.strip(),
        tarih=veri.tarih,
        afis_url=veri.afis_url,
        il_id=veri.il_id,
        kategori_id=veri.kategori_id,
    )
    db.add(yeni)
    db.commit()
    return etkinlik_detay_hazirla(_etkinlik_yukle_veya_404(db, yeni.id))


@router.put("/{etkinlik_id}", response_model=EtkinlikDetayYanit)
def etkinlik_guncelle(
    etkinlik_id: int,
    veri: EtkinlikGuncelle,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> EtkinlikDetayYanit:
    etkinlik = db.get(Etkinlik, etkinlik_id)
    if etkinlik is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")

    guncel_alanlar = veri.model_dump(exclude_unset=True)
    if "il_id" in guncel_alanlar and db.get(Il, guncel_alanlar["il_id"]) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seçilen il bulunamadı.")
    if "kategori_id" in guncel_alanlar and db.get(Kategori, guncel_alanlar["kategori_id"]) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Seçilen kategori bulunamadı.")

    for alan, deger in guncel_alanlar.items():
        if isinstance(deger, str) and alan in {"baslik", "mekan"}:
            deger = deger.strip()
        setattr(etkinlik, alan, deger)

    db.commit()
    return etkinlik_detay_hazirla(_etkinlik_yukle_veya_404(db, etkinlik_id))


@router.delete("/{etkinlik_id}", status_code=status.HTTP_204_NO_CONTENT)
def etkinlik_sil(
    etkinlik_id: int,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Response:
    etkinlik = db.get(Etkinlik, etkinlik_id)
    if etkinlik is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")
    db.delete(etkinlik)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.post(
    "/{etkinlik_id}/fiyatlar",
    response_model=BiletFiyatiYanit,
    status_code=status.HTTP_201_CREATED,
)
def bilet_fiyati_ekle(
    etkinlik_id: int,
    veri: BiletFiyatiOlustur,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> BiletFiyati:
    if db.get(Etkinlik, etkinlik_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Etkinlik bulunamadı.")
    if db.get(Platform, veri.platform_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Platform bulunamadı.")

    yeni_fiyat = BiletFiyati(
        etkinlik_id=etkinlik_id,
        platform_id=veri.platform_id,
        fiyat=veri.fiyat,
        bilet_turu=veri.bilet_turu.strip(),
        satis_url=veri.satis_url,
        stokta_var=veri.stokta_var,
    )
    db.add(yeni_fiyat)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Bu etkinlik için seçilen platformda zaten bir fiyat kaydı mevcut.",
        )

    return db.scalar(
        select(BiletFiyati)
        .options(selectinload(BiletFiyati.platform))
        .where(BiletFiyati.id == yeni_fiyat.id)
    )


@router.put("/{etkinlik_id}/fiyatlar/{fiyat_id}", response_model=BiletFiyatiYanit)
def bilet_fiyati_guncelle(
    etkinlik_id: int,
    fiyat_id: int,
    veri: BiletFiyatiGuncelle,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> BiletFiyati:
    fiyat_kaydi = db.scalar(
        select(BiletFiyati)
        .options(selectinload(BiletFiyati.platform))
        .where(BiletFiyati.id == fiyat_id, BiletFiyati.etkinlik_id == etkinlik_id)
    )
    if fiyat_kaydi is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bilet fiyatı bulunamadı.")

    for alan, deger in veri.model_dump(exclude_unset=True).items():
        if isinstance(deger, str) and alan == "bilet_turu":
            deger = deger.strip()
        setattr(fiyat_kaydi, alan, deger)

    db.commit()
    db.refresh(fiyat_kaydi)
    return fiyat_kaydi


@router.delete("/{etkinlik_id}/fiyatlar/{fiyat_id}", status_code=status.HTTP_204_NO_CONTENT)
def bilet_fiyati_sil(
    etkinlik_id: int,
    fiyat_id: int,
    db: Session = Depends(get_db),
    _: Kullanici = Depends(yonetici_gerekli),
) -> Response:
    fiyat_kaydi = db.scalar(
        select(BiletFiyati).where(
            BiletFiyati.id == fiyat_id, BiletFiyati.etkinlik_id == etkinlik_id
        )
    )
    if fiyat_kaydi is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bilet fiyatı bulunamadı.")
    db.delete(fiyat_kaydi)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)