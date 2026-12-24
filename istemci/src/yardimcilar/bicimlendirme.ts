const paraBicimleyici = new Intl.NumberFormat("tr-TR", {
  style: "currency",
  currency: "TRY",
  minimumFractionDigits: 2,
});

const tarihBicimleyici = new Intl.DateTimeFormat("tr-TR", {
  dateStyle: "medium",
  timeStyle: "short",
});

export function fiyatBicimle(deger: string | number | null): string {
  if (deger === null) return "Fiyat girilmedi";
  return paraBicimleyici.format(Number(deger));
}

export function tarihBicimle(isoTarih: string): string {
  return tarihBicimleyici.format(new Date(isoTarih));
}