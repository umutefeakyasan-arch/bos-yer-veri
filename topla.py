import csv
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

URL = "https://api.ibb.gov.tr/ispark/Park"
TR = timezone(timedelta(hours=3))


def main():
    istek = urllib.request.Request(URL, headers={"User-Agent": "bos-yer-veri-toplayici"})
    try:
        with urllib.request.urlopen(istek, timeout=30) as r:
            parklar = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print("Veri alinamadi:", e)
        return 1

    if not isinstance(parklar, list) or not parklar:
        print("Beklenmeyen veri bicimi")
        return 1

    simdi = datetime.now(TR)
    ts = int(simdi.timestamp())
    gun = simdi.strftime("%Y-%m-%d")
    os.makedirs("data", exist_ok=True)

    # Park bilgileri (ad, konum, kapasite): sadece degisirse commit olusur
    statik = []
    for p in parklar:
        if "parkID" not in p:
            continue
        statik.append({
            "id": p.get("parkID"),
            "ad": p.get("parkName"),
            "lat": p.get("lat"),
            "lng": p.get("lng"),
            "kapasite": p.get("capacity"),
            "ilce": p.get("district"),
            "tur": p.get("parkType"),
        })
    statik.sort(key=lambda x: x["id"])
    with open("data/parklar.json", "w", encoding="utf-8") as f:
        json.dump(statik, f, ensure_ascii=False, indent=0)

    # Doluluk: her calismada park basina bir satir
    dosya = f"data/doluluk-{gun}.csv"
    yeni = not os.path.exists(dosya)
    with open(dosya, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["zaman", "park_id", "bos", "acik"])
        for p in parklar:
            if "parkID" not in p:
                continue
            w.writerow([ts, p.get("parkID"), p.get("emptyCapacity"), p.get("isOpen")])

    print(f"{len(parklar)} park kaydedildi: {dosya}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
