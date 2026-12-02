from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Biletdex API",
    description="Etkinlik Bilet Fiyatlarını platformlar arası karşılaştırma servisi",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = ["http://localhost:5173"],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
    expose_headers = ["X-Toplam-Kayit"]
)

@app.get("/saglik", tags=["sistem"])
def saglik_kontrolü() -> dict[str, str]:
    return {"durum": "calisiyor"}