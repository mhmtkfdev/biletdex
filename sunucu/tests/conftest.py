from anyio import NoEventLoopError
from collections.abc import Generator
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool
from app.guvenlik import erisim_tokeni_olustur, sifre_ozetle
from app.main import app
from app.modeller import BiletFiyati, Etkinlik, Il, Kategori, Kullanici, Platform
from app.veritabani import Base, get_db

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

@event.listens_for(test_engine, "connect")
def _test_sqlite_fk_aktif(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)

@pytest.fixture()
def db_oturumu() -> Generator[Session, None, None]:
    Base.metadata.create_all(bind=test_engine)
    oturum = TestSessionLocal()
    try:
        yield oturum
    finally:
        oturum.close()
        Base.metadata.drop_all(bind=test_engine)

@pytest.fixture()
def istemci(db_oturumu: Session) -> Generator[TestClient, None, None]:
    def _test_get_db() -> Generator[Session, None, None]:
        yield db_oturumu
    
    app.dependency_overrides[get_db] = _test_get_db
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()

@pytest.fixture()
def yonetici_baslik(db_oturumu: Session) -> dict[str, str]:
    yonetici = Kullanici(
        ad_soyad = "Test Yönetici",
        eposta= "yonetici@test.com",
        sifre_ozeti = sifre_ozetle("Yonetici123!"),
        rol= "yonetici"
    )
    db_oturumu.add(yonetici)
    db_oturumu.commit()
    db_oturumu.refresh(yonetici)
    token = erisim_tokeni_olustur(yonetici.id, yonetici.rol)
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture()
def uye_baslik(db_oturumu: Session) -> dict[str, str]:
    uye = Kullanici(
        ad_soyad= "Birinci Üye",
        eposta= "uye1@test.com",
        sifre_ozeti= sifre_ozetle("Uye12345!"),
        rol="uye"
    )
    db_oturumu.add(uye)
    db_oturumu.commit()
    db_oturumu.refresh(uye)
    token = erisim_tokeni_olustur(uye.id, uye.rol)
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture()
def ikinci_uye_baslik(db_oturumu: Session) -> dict[str, str]:
    uye2 = Kullanici(
        ad_soyad = "İkinci Üye",
        eposta= "uye2@test.com",
        sifre_ozeti= sifre_ozetle("Uye12345!"),
        rol="uye",
    )
    db_oturumu.add(uye2)
    db_oturumu.commit()
    db_oturumu.refresh(uye2)
    token = erisim_tokeni_olustur(uye2.id, uye2.rol)
    return  {"Authorization": f"Bearer {token}"}

@pytest.fixture()
def ornek_veri(db_oturumu: Session) -> dict[str, int]:
    istanbul = Il(ad="İstanbul", plaka_kodu=34)
    ankara = Il(ad="Ankara", plaka_kodu=6)
    konser = Kategori(ad= "Konser", aciklama= "Müzik Etkinlikleri")
    tiyatro = Kategori(ad="Tiyatro", aciklama="Sahne Oyunları")
    biletix = Platform(ad= "Biletix", web_sitesi= "https://www.biletix.com")
    bubilet = Platform(ad= "Bubilet", web_sitesi= "https://www.bubilet.com.tr")
    db_oturumu.add_all([istanbul, ankara, konser, tiyatro, biletix, bubilet])
    db_oturumu.flush()

    gelecek = datetime.now(timezone.utc) + timedelta(days=10)
    etkinlik_pahali = Etkinlik(
        baslik= "Büyük Rock Konseri", 
        mekan="Harbiye Açıkhava",
        tarih=gelecek,
        il_id=istanbul.id,
        kategori_id=konser.id
    )
    etkinlik_ucuz = Etkinlik(
        baslik="Klasik Tiyatro Gecesi",
        mekan="Ankara Sahnesi",
        tarih=gelecek + timedelta(days=2),
        il_id=ankara.id,
        kategori_id=tiyatro.id,
    )
    db_oturumu.add_all([etkinlik_pahali, etkinlik_ucuz])
    db_oturumu.flush()

    db_oturumu.add_all(
        [
            BiletFiyati(
                etkinlik_id=etkinlik_pahali.id,
                platform_id=biletix.id,
                fiyat=Decimal("950.00"),
                bilet_turu="Genel Giriş",
            ),
            BiletFiyati(
                etkinlik_id=etkinlik_pahali.id,
                platform_id=bubilet.id,
                fiyat=Decimal("820.00"),
                bilet_turu="Genel Giriş",
            ),
            BiletFiyati(
                etkinlik_id=etkinlik_ucuz.id,
                platform_id=bubilet.id,
                fiyat=Decimal("400.00"),
                bilet_turu="Tam Bilet",
            ),
        ]
    )
    db_oturumu.commit()
    return {
        "istanbul_id": istanbul.id,
        "ankara_id": ankara.id,
        "konser_id": konser.id,
        "tiyatro_id": tiyatro.id,
        "biletix_id": biletix.id,
        "bubilet_id": bubilet.id,
        "etkinlik_pahali_id": etkinlik_pahali.id,
        "etkinlik_ucuz_id": etkinlik_ucuz.id,
    }
