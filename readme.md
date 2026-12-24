# Biletdex — Etkinlik Bilet Fiyat Karşılaştırma Platformu

**Biletdex**, Türkiye genelindeki konser, tiyatro, stand-up, festival ve klasik müzik etkinliklerinin farklı bilet satış platformlarındaki (**Biletix, Passo, Bubilet, Biletinial**) fiyatlarını tek ekranda karşılaştıran tam yığın (full-stack) bir web uygulamasıdır.

Ziyaretçiler etkinlikleri **il** ve **kategoriye** göre süzüp en uygun fiyata göre sıralayabilir; üyeler ilgilendikleri etkinlikleri ve kategorileri favorilerine ekleyebilir; yöneticiler ise etkinlik, tanım ve platform bilet fiyatlarını yönetebilir. Arayüz ayrıca `localStorage` destekli **açık/karanlık tema** seçeneği sunar.

## Klasör Yapısı

```text
akakce_bilet/
├── sunucu/                  # FastAPI, SQLAlchemy 2, Pydantic 2, SQLite, PyJWT, bcrypt, pytest
│   ├── app/
│   │   ├── main.py
│   │   ├── ayarlar.py
│   │   ├── veritabani.py
│   │   ├── modeller.py
│   │   ├── semalar.py
│   │   ├── guvenlik.py
│   │   ├── tohum.py
│   │   └── yonlendiriciler/ # auth.py, tanimlar.py, etkinlikler.py, favoriler.py
│   ├── tests/               # conftest.py + 4 modülde 20 pytest testi
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_tanimlar.py
│   │   ├── test_etkinlikler.py
│   │   └── test_favoriler.py
│   ├── .env.example
│   └── requirements.txt
└── istemci/                 # React 19, TypeScript, Vite, react-router, Düz CSS (Flexbox/Grid)
    ├── src/
    │   ├── api/             # istemci.ts
    │   ├── baglam/          # authBaglam.ts, AuthProvider.tsx
    │   ├── components/      # KorunanSayfa.tsx, yerlesim.tsx
    │   ├── sayfalar/        # AnaSayfa, EtkinlikDetaySayfasi, FavorilerimSayfasi, GirisSayfasi, KayitSayfasi, YonetimSayfasi
    │   ├── tipler/          # index.ts
    │   ├── yardimcilar/     # bicimlendirme.ts
    │   ├── App.tsx
    │   ├── index.css
    │   └── main.tsx
    ├── .env.example
    ├── index.html
    ├── package.json
    └── vite.config.ts
```

## Gereksinimler ve Araç Sürümleri

- **Python:** 3.12 (3.10+ uyumlu)
- **Node.js:** 24 LTS (en az 22) ve `npm`
- **Veritabanı:** SQLite 3 (dosya tabanlı, ayrı kurulum gerektirmez)

## Sıfırdan Kurulum ve Çalıştırma

### 1. Arka Uç (`sunucu/`)

```powershell
cd sunucu
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`sunucu/.env` dosyasındaki `SECRET_KEY` değerini güçlü ve rastgele bir anahtarla güncelleyin (ör. `python -c "import secrets; print(secrets.token_hex(32))"` çıktısı). `DATABASE_URL` alanının `sqlite:///./biletdex.db` olarak tanımlı olduğundan emin olun.

Örnek verileri tek komutla yükleyin ve sunucuyu başlatın:

```powershell
python -m app.tohum
uvicorn app.main:app --reload --port 8001
```

*(Not: `8000` portunuz müsaitse `--port 8000` kullanıp `istemci/.env` dosyasındaki `VITE_API_URL` adresini buna göre güncelleyebilirsiniz.)*

- Swagger API Dokümantasyonu: `http://127.0.0.1:8001/docs`
- Sağlık Kontrolü: `http://127.0.0.1:8001/saglik`

### 2. Ön Yüz (`istemci/`)

Yeni bir terminal açarak proje kök dizininden çalıştırın:

```powershell
cd istemci
npm install
Copy-Item .env.example .env
npm run dev
```

`istemci/.env` içinde `VITE_API_URL=http://127.0.0.1:8001` tanımlı olmalıdır.

- Uygulama Adresi: `http://localhost:5173`

## Deneme Hesapları (`python -m app.tohum` sonrası)

| Rol | E-posta | Şifre | Yetki Özeti |
| :--- | :--- | :--- | :--- |
| **Yönetici (`yonetici`)** | `yonetici@biletdex.com` | `Yonetici123!` | İl, kategori, platform, etkinlik ve bilet fiyatı ekleme/güncelleme/silme + favoriler |
| **Üye (`uye`)** | `uye@biletdex.com` | `Uye123!` | Etkinlik ve kategori favorileme, yalnızca kendi favorilerini yönetme |
| **Üye 2 (`uye`)** | `ayse@biletdex.com` | `Uye123!` | Sahiplik denetimi (`403`) testleri için ikinci üye hesabı |

## Testlerin Çalıştırılması ve Doğrulama

### Arka Uç (`pytest` — 4 dosyada toplam 20 test)

- `test_auth.py` (5 test): Sağlık kontrolü, kayıt (parola gizliliği), mükerrer e-posta (`409`), giriş/hatalı şifre (`401`), tokensiz profil (`401`).
- `test_tanimlar.py` (4 test): Tokensiz il ekleme (`401`), üye rolüyle il ekleme (`403`), bağlı etkinliği olan ili silme (`409`), geçersiz plaka (`422`).
- `test_etkinlikler.py` (7 test): Üye rolüyle etkinlik ekleme (`403`), fiyata göre artan sıralama, il/kategori süzgeci, detay sayfası fiyat sıralaması, sayfalama + `X-Toplam-Kayit`, aynı platforma ikinci fiyat (`409`), olmayan etkinlik (`404`).
- `test_favoriler.py` (4 test): Tokensiz favori (`401`), başkasının favori etkinliğini silme (`403`), başkasının favori kategorisini silme (`403`), aynı favori (`409`) ve kendi favorisini silme (`204`).

```powershell
cd sunucu
.\.venv\Scripts\Activate.ps1
python -m pytest -v
```

### Ön Yüz (TypeScript tip kontrolü ve üretim derlemesi)

```powershell
cd istemci
npx tsc --noEmit
npm run build
```

## API Uç Nokta Özeti

| Metot | Yol | Erişim | Açıklama / Durum Kodları |
| :--- | :--- | :--- | :--- |
| `GET` | `/saglik` | Herkes | Servis sağlık kontrolü (`200`) |
| `POST` | `/auth/kayit` | Herkes | Yeni üye kaydı (`201`, mükerrer e-posta `409`, doğrulama `422`) |
| `POST` | `/auth/token` | Herkes | OAuth2 form tabanlı giriş ve JWT üretimi (`200` / `401`) |
| `GET` | `/auth/ben` | Giriş yapmış | Aktif kullanıcının profil bilgileri (`200` / `401`) |
| `GET` | `/iller`, `/kategoriler`, `/platformlar` | Herkes | Sabit tanımları listeleme (`200`) |
| `POST/PUT/DELETE` | `/iller`, `/kategoriler`, `/platformlar` | Yönetici | Tanım yönetimi (`200`/`201`/`204`, `401`, `403`, `404`, `409`, `422`) |
| `GET` | `/etkinlikler` | Herkes | İl, kategori, arama süzgeci; fiyat/tarih sıralaması; `sayfa`/`boyut` ve `X-Toplam-Kayit` başlığı (`200`) |
| `GET` | `/etkinlikler/{etkinlik_id}` | Herkes | Etkinlik detayı ve ucuzdan pahalıya sıralı platform bilet fiyatları (`200` / `404`) |
| `POST/PUT/DELETE` | `/etkinlikler`, `/etkinlikler/{etkinlik_id}` | Yönetici | Etkinlik oluşturma, güncelleme ve silme (`200`/`201`/`204`, `401`, `403`, `404`, `422`) |
| `POST/PUT/DELETE` | `/etkinlikler/{etkinlik_id}/fiyatlar(/{fiyat_id})` | Yönetici | Platform bilet fiyatı yönetimi (`UNIQUE(etkinlik_id, platform_id)` → `409`) |
| `GET/POST/DELETE` | `/favoriler/etkinlikler(/{favori_id})` | Giriş yapmış | Favori etkinlikler (`200`/`201`/`204`, `401`, tekrar `409`, başkasının kaydı `403`, yok `404`) |
| `GET/POST/DELETE` | `/favoriler/kategoriler(/{favori_id})` | Giriş yapmış | Favori kategoriler (`200`/`201`/`204`, `401`, tekrar `409`, başkasının kaydı `403`, yok `404`) |

## Bilinen Eksikler ve Kapsam Sınırları

- Uygulama üzerinden gerçek ödeme veya bilet satışı yapılmaz; kullanıcı en uygun fiyatı seçtiğinde ilgili bilet platformunun satış sayfasına yönlendirilir.
- Dış bilet sitelerindeki bot korumaları, kullanım koşulları ve çevrimdışı test tekrarlanabilirliği nedeniyle canlı web scraping yerine yönetici paneli CRUD uç noktaları ve tek komutla çalışan tohum verisi (`python -m app.tohum`) mimarisi tercih edilmiştir.
- Ön yüz bileşenlerinde ek arayüz kütüphanesi veya Redux kullanılmamış, tüm stiller düz CSS (Flexbox/Grid ve CSS değişkenleri ile karanlık tema) olarak yazılmıştır.
