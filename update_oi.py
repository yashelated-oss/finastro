import csv, datetime as dt, io, os, sys, urllib.request, zipfile

URL = "https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{}_F_0000.csv.zip"

def filtered(raw, day):
    rows = [r for r in csv.DictReader(io.StringIO(raw))
            if r["FinInstrmTp"] == "STO" and r["XpryDt"] >= day.isoformat()]
    near = {}
    for r in rows:
        s = r["TckrSymb"]
        near[s] = min(near.get(s, r["XpryDt"]), r["XpryDt"])
    keep = ["FinInstrmTp", "TckrSymb", "XpryDt", "StrkPric", "OptnTp", "OpnIntrst", "UndrlygPric"]
    out = io.StringIO()
    w = csv.DictWriter(out, keep, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(r for r in rows if r["XpryDt"] == near[r["TckrSymb"]])
    return out.getvalue(), len(near)

def main():
    today = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date()
    for back in range(8):
        day = today - dt.timedelta(days=back)
        req = urllib.request.Request(URL.format(day.strftime("%Y%m%d")),
                                     headers={"User-Agent": "Mozilla/5.0"})
        try:
            data = urllib.request.urlopen(req, timeout=60).read()
            z = zipfile.ZipFile(io.BytesIO(data))
        except Exception as e:
            print(day, "not available:", e)
            continue
        text, n = filtered(z.read(z.namelist()[0]).decode("utf-8-sig"), day)
        if not n:
            sys.exit("File downloaded but no stock options found")
        os.makedirs("oi", exist_ok=True)
        open("oi/latest.csv", "w").write(text)
        open("oi/date.txt", "w").write(day.isoformat())
        print("Saved", day, n, "stocks")
        return
    sys.exit("No bhavcopy could be downloaded")

if __name__ == "__main__":
    main()
