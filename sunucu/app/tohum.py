from datetime import datetime, timedelta, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import modeller  
from app.guvenlik import sifre_ozetle
from app.modeller import (
    BiletFiyati,
    Etkinlik,
    FavoriEtkinlik,
    FavoriKategori,
    Il,
    Kategori,
    Kullanici,
    Platform,
)
from app.veritabani import Base, SessionLocal, engine


def _kullanici_ekle(db: Session, ad_soyad: str, eposta: str, sifre: str, rol: str) -> Kullanici:
    mevcut = db.scalar(select(Kullanici).where(Kullanici.eposta == eposta))
    if mevcut is not None:
        return mevcut
    yeni = Kullanici(
        ad_soyad=ad_soyad,
        eposta=eposta,
        sifre_ozeti=sifre_ozetle(sifre),
        rol=rol,
    )
    db.add(yeni)
    db.flush()
    return yeni


def _il_ekle(db: Session, ad: str, plaka_kodu: int) -> Il:
    mevcut = db.scalar(select(Il).where(Il.plaka_kodu == plaka_kodu))
    if mevcut is not None:
        return mevcut
    yeni = Il(ad=ad, plaka_kodu=plaka_kodu)
    db.add(yeni)
    db.flush()
    return yeni


def _kategori_ekle(db: Session, ad: str, aciklama: str) -> Kategori:
    mevcut = db.scalar(select(Kategori).where(Kategori.ad == ad))
    if mevcut is not None:
        return mevcut
    yeni = Kategori(ad=ad, aciklama=aciklama)
    db.add(yeni)
    db.flush()
    return yeni


def _platform_ekle(db: Session, ad: str, web_sitesi: str) -> Platform:
    mevcut = db.scalar(select(Platform).where(Platform.ad == ad))
    if mevcut is not None:
        return mevcut
    yeni = Platform(ad=ad, web_sitesi=web_sitesi)
    db.add(yeni)
    db.flush()
    return yeni


def tohumla() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        _kullanici_ekle(db, "Sistem Yöneticisi", "yonetici@biletdex.com", "Yonetici123!", "yonetici")
        uye = _kullanici_ekle(db, "Demo Üye", "uye@biletdex.com", "Uye123!", "uye")
        _kullanici_ekle(db, "Ayşe Demir", "ayse@biletdex.com", "Uye123!", "uye")

        
        iller = {
            "İstanbul": _il_ekle(db, "İstanbul", 34),
            "Ankara": _il_ekle(db, "Ankara", 6),
            "İzmir": _il_ekle(db, "İzmir", 35),
            "Trabzon": _il_ekle(db, "Trabzon", 61),
            "Antalya": _il_ekle(db, "Antalya", 7),
            "Bursa": _il_ekle(db, "Bursa", 16),
        }

        kategoriler = {
            "Konser": _kategori_ekle(db, "Konser", "Canlı müzik, rock, pop ve akustik konserler"),
            "Tiyatro": _kategori_ekle(db, "Tiyatro", "Devlet ve özel tiyatro sahne oyunları"),
            "Stand-Up": _kategori_ekle(db, "Stand-Up", "Tek kişilik komedi ve sahne gösterileri"),
            "Festival": _kategori_ekle(db, "Festival", "Açık hava müzik ve kültür festivalleri"),
            "Klasik Müzik": _kategori_ekle(db, "Klasik Müzik", "Senfoni, oda müziği ve opera dinletileri"),
        }
        platformlar = {
            "Biletix": _platform_ekle(db, "Biletix", "https://www.biletix.com"),
            "Passo": _platform_ekle(db, "Passo", "https://www.passo.com.tr"),
            "Bubilet": _platform_ekle(db, "Bubilet", "https://www.bubilet.com.tr"),
            "Biletinial": _platform_ekle(db, "Biletinial", "https://biletinial.com"),
        }

        taban_tarih = datetime.now(timezone.utc).replace(hour=20, minute=0, second=0, microsecond=0)
        etkinlik_verileri = [
            {
                "baslik": "Duman — Harbiye Açıkhava Konseri",
                "aciklama": "Duman en sevilen şarkılarıyla Harbiye Cemil Topuzlu Açıkhava Tiyatrosu'nda.",
                "mekan": "Harbiye Cemil Topuzlu Açıkhava",
                "gun_sonra": 12,
                "il": "İstanbul",
                "kategori": "Konser",
                "fiyatlar": [
                    ("Biletix", "950.00", "Genel Giriş", True),
                    ("Passo", "890.00", "Genel Giriş", True),
                    ("Bubilet", "840.00", "Erken Dönem", True),
                    ("Biletinial", "910.00", "Genel Giriş", True),
                ],
            },
            {
                "baslik": "Mor ve Ötesi — Senfonik Gece",
                "aciklama": "Büyük senfoni orkestrası eşliğinde özel konser gecesi.",
                "mekan": "Zorlu PSM Turkcell Sahnesi",
                "gun_sonra": 18,
                "il": "İstanbul",
                "kategori": "Konser",
                "fiyatlar": [
                    ("Biletix", "1450.00", "2. Kategori", True),
                    ("Passo", "1390.00", "2. Kategori", True),
                    ("Bubilet", "1250.00", "Balkon", False),
                ],
            },
            {
                "baslik": "Amadeus — Tiyatro Oyunu",
                "aciklama": "Wolfgang Amadeus Mozart ve Antonio Salieri'nin unutulmaz hikâyesi.",
                "mekan": "Uniq Hall",
                "gun_sonra": 9,
                "il": "İstanbul",
                "kategori": "Tiyatro",
                "fiyatlar": [
                    ("Biletix", "720.00", "Salon", True),
                    ("Biletinial", "650.00", "Salon", True),
                    ("Bubilet", "690.00", "Salon", True),
                ],
            },
            {
                "baslik": "Cem Yılmaz — CMXXIV",
                "aciklama": "Yeni tek kişilik stand-up gösterisi.",
                "mekan": "Zorlu PSM Ana Tiyatro",
                "gun_sonra": 25,
                "il": "İstanbul",
                "kategori": "Stand-Up",
                "fiyatlar": [
                    ("Biletix", "1600.00", "3. Kategori", True),
                    ("Passo", "1520.00", "3. Kategori", True),
                ],
            },
            {
                "baslik": "Mabel Matiz — Ankara Konseri",
                "aciklama": "Yeni albüm turnesi kapsamında Ankara açık hava konseri.",
                "mekan": "ODTÜ Vişnelik Çim Amfi",
                "gun_sonra": 15,
                "il": "Ankara",
                "kategori": "Konser",
                "fiyatlar": [
                    ("Bubilet", "780.00", "Ayakta", True),
                    ("Biletix", "850.00", "Ayakta", True),
                    ("Passo", "820.00", "Ayakta", True),
                ],
            },
            {
                "baslik": "Zengin Mutfağı — Tiyatro",
                "aciklama": "Vasıf Öngören'in klasiği sahnede.",
                "mekan": "MEB Şura Salonu",
                "gun_sonra": 7,
                "il": "Ankara",
                "kategori": "Tiyatro",
                "fiyatlar": [
                    ("Biletinial", "480.00", "Tam Bilet", True),
                    ("Bubilet", "510.00", "Tam Bilet", True),
                    ("Biletix", "540.00", "Tam Bilet", True),
                ],
            },
            {
                "baslik": "Doğu Demirkol — Stand-Up",
                "aciklama": "Ankara seyircisiyle buluşan tek kişilik komedi gecesi.",
                "mekan": "Congresium Ankara",
                "gun_sonra": 20,
                "il": "Ankara",
                "kategori": "Stand-Up",
                "fiyatlar": [
                    ("Bubilet", "620.00", "Balkon", True),
                    ("Biletinial", "590.00", "Balkon", True),
                    ("Biletix", "660.00", "Salon", True),
                ],
            },
            {
                "baslik": "CSO — Beethoven 9. Senfoni",
                "aciklama": "Cumhurbaşkanlığı Senfoni Orkestrası özel sezon konseri.",
                "mekan": "CSO Ada Ankara Ana Salon",
                "gun_sonra": 14,
                "il": "Ankara",
                "kategori": "Klasik Müzik",
                "fiyatlar": [
                    ("Biletinial", "320.00", "2. Balkon", True),
                    ("Passo", "350.00", "2. Balkon", True),
                ],
            },
            {
                "baslik": "Teoman — İzmir Açıkhava",
                "aciklama": "Akustik ve rock klasikleriyle unutulmaz İzmir akşamı.",
                "mekan": "Kültürpark Açıkhava Tiyatrosu",
                "gun_sonra": 11,
                "il": "İzmir",
                "kategori": "Konser",
                "fiyatlar": [
                    ("Bubilet", "760.00", "Genel Giriş", True),
                    ("Biletix", "830.00", "Genel Giriş", True),
                    ("Passo", "795.00", "Genel Giriş", True),
                ],
            },
            {
                "baslik": "Ege Gençlik Müzik Festivali",
                "aciklama": "İki gün boyunca 10'dan fazla sanatçının sahne alacağı açık hava festivali.",
                "mekan": "İzmir Arena",
                "gun_sonra": 30,
                "il": "İzmir",
                "kategori": "Festival",
                "fiyatlar": [
                    ("Bubilet", "1100.00", "Kombine", True),
                    ("Passo", "1180.00", "Kombine", True),
                    ("Biletix", "1240.00", "Kombine", True),
                ],
            },
            {
                "baslik": "Karadeniz Rock & Akustik Gecesi",
                "aciklama": "Trabzon'da genç gruplar ve sevilen sanatçılarla canlı konser.",
                "mekan": "KTÜ Osman Turan Kültür Merkezi",
                "gun_sonra": 10,
                "il": "Trabzon",
                "kategori": "Konser",
                "fiyatlar": [
                    ("Biletinial", "340.00", "Öğrenci / Genel", True),
                    ("Bubilet", "360.00", "Genel Giriş", True),
                    ("Biletix", "395.00", "Genel Giriş", True),
                ],
            },
            {
                "baslik": "Bir Delinin Hatıra Defteri",
                "aciklama": "Gogol'un ölümsüz eserinden uyarlanan tek kişilik tiyatro oyunu.",
                "mekan": "Trabzon Devlet Tiyatrosu Haluk Ongan Sahnesi",
                "gun_sonra": 6,
                "il": "Trabzon",
                "kategori": "Tiyatro",
                "fiyatlar": [
                    ("Biletinial", "220.00", "Tam Bilet", True),
                    ("Bubilet", "250.00", "Tam Bilet", True),
                ],
            },
            {
                "baslik": "Karadeniz Komedi Stand-Up Gecesi",
                "aciklama": "Üç komedyenle kahkaha dolu açık mikrofon ve stand-up akşamı.",
                "mekan": "Hamamizade İhsan Bey Kültür Merkezi",
                "gun_sonra": 16,
                "il": "Trabzon",
                "kategori": "Stand-Up",
                "fiyatlar": [
                    ("Bubilet", "290.00", "Genel Giriş", True),
                    ("Biletinial", "275.00", "Genel Giriş", True),
                    ("Passo", "310.00", "Genel Giriş", True),
                ],
            },
            {
                "baslik": "Antalya Caz ve Akdeniz Festivali",
                "aciklama": "Uluslararası caz müzisyenleriyle üç günlük sahil festivali.",
                "mekan": "Antalya Açıkhava Tiyatrosu",
                "gun_sonra": 28,
                "il": "Antalya",
                "kategori": "Festival",
                "fiyatlar": [
                    ("Biletix", "980.00", "Günlük Giriş", True),
                    ("Bubilet", "920.00", "Günlük Giriş", True),
                    ("Biletinial", "945.00", "Günlük Giriş", True),
                ],
            },
            {
                "baslik": "Bursa Bölge Devlet Senfoni — Vivaldi Dört Mevsim",
                "aciklama": "Klasik müziğin başyapıtı canlı keman solosuyla sahnede.",
                "mekan": "Merinos Atatürk Kongre ve Kültür Merkezi",
                "gun_sonra": 19,
                "il": "Bursa",
                "kategori": "Klasik Müzik",
                "fiyatlar": [
                    ("Biletinial", "260.00", "Salon", True),
                    ("Biletix", "295.00", "Salon", True),
                ],
            },
        ]

        olusturulan_etkinlikler: list[Etkinlik] = []
        for veri in etkinlik_verileri:
            mevcut = db.scalar(select(Etkinlik).where(Etkinlik.baslik == veri["baslik"]))
            if mevcut is None:
                etkinlik = Etkinlik(
                    baslik=veri["baslik"],
                    aciklama=veri["aciklama"],
                    mekan=veri["mekan"],
                    tarih=taban_tarih + timedelta(days=veri["gun_sonra"]),
                    il_id=iller[veri["il"]].id,
                    kategori_id=kategoriler[veri["kategori"]].id,
                )
                db.add(etkinlik)
                db.flush()
            else:
                etkinlik = mevcut

            olusturulan_etkinlikler.append(etkinlik)

            for plat_ad, fiyat_str, bilet_turu, stokta_var in veri["fiyatlar"]:
                platform = platformlar[plat_ad]
                fiyat_var_mi = db.scalar(
                    select(BiletFiyati).where(
                        BiletFiyati.etkinlik_id == etkinlik.id,
                        BiletFiyati.platform_id == platform.id,
                    )
                )
                if fiyat_var_mi is None:
                    db.add(
                        BiletFiyati(
                            etkinlik_id=etkinlik.id,
                            platform_id=platform.id,
                            fiyat=Decimal(fiyat_str),
                            bilet_turu=bilet_turu,
                            satis_url=platform.web_sitesi,
                            stokta_var=stokta_var,
                        )
                    )

        for etkinlik in olusturulan_etkinlikler[:2]:
            fav_var = db.scalar(
                select(FavoriEtkinlik).where(
                    FavoriEtkinlik.kullanici_id == uye.id,
                    FavoriEtkinlik.etkinlik_id == etkinlik.id,
                )
            )
            if fav_var is None:
                db.add(FavoriEtkinlik(kullanici_id=uye.id, etkinlik_id=etkinlik.id))

        for kat_ad in ("Konser", "Stand-Up"):
            kat = kategoriler[kat_ad]
            fav_kat_var = db.scalar(
                select(FavoriKategori).where(
                    FavoriKategori.kullanici_id == uye.id,
                    FavoriKategori.kategori_id == kat.id,
                )
            )
            if fav_kat_var is None:
                db.add(FavoriKategori(kullanici_id=uye.id, kategori_id=kat.id))

        db.commit()
        print("Tohum verisi başarıyla yüklendi")
        print("  Yönetici: yonetici@biletdex.com / Yonetici123!")
        print("  Üye:      uye@biletdex.com / Uye123!")
        print("  Üye 2:    ayse@biletdex.com / Uye123!")
    finally:
        db.close()


if __name__ == "__main__":
    tohumla()