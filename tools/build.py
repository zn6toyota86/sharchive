#!/usr/bin/env python3
"""Sharchive のデータを組み立てる。
  python3 tools/build.py [--ledger 台帳.xlsx] [--floorplan floorplan.svg] [--placeholders]
- 台帳の「公開=する」の行から js/photos.js を作る（ファイル名・x・y だけ。キャプション等は出さない）
- floorplan.svg のメタデータを除き、図の範囲に切り詰めて index.html に埋め込む
- --placeholders: photos/ と assets/ に無いファイルの仮画像を作る（本番画像は上書きしない）
"""
import argparse, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWBOX = "235 85 530 782"   # floorplan.svg (1000x1000) 内の図の範囲＋余白

def load_photos(path):
    import openpyxl
    ws = openpyxl.load_workbook(path, data_only=True)["台帳"]
    rows = list(ws.iter_rows(values_only=True))
    h = {str(v).strip(): i for i, v in enumerate(rows[0]) if v is not None}
    out, skipped = [], []
    for r in rows[1:]:
        f = r[h["ファイル名"]]
        if not f: continue
        if str(r[h["公開"]]).strip() != "する": skipped.append(f); continue
        x, y = r[h["x"]], r[h["y"]]
        if x is None or y is None: skipped.append(f); continue
        out.append({"id": str(r[h["写真ID"]]), "file": str(f).strip(), "x": round(float(x), 1), "y": round(float(y), 1)})
    return out, skipped

def floorplan_svg(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    s = re.sub(r'\s+xmlns:c2pa="[^"]*"', "", s)
    s = re.sub(r'<svg\b[^>]*>', f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{VIEWBOX}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="Floor plan">', s, count=1)
    return s.strip()

def placeholders(photos):
    from PIL import Image, ImageDraw, ImageFont
    def font(n):
        for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/System/Library/Fonts/Helvetica.ttc"]:
            if os.path.exists(p): return ImageFont.truetype(p, n)
        return ImageFont.load_default()
    for ph in photos:
        p = os.path.join(ROOT, "photos", ph["file"])
        if os.path.exists(p): continue
        im = Image.new("RGB", (1200, 900), (236, 236, 236)); d = ImageDraw.Draw(im)
        d.text((600, 420), ph["file"], fill=(60, 60, 60), font=font(64), anchor="mm")
        d.text((600, 500), f"placeholder  ({ph['x']}, {ph['y']})", fill=(140, 140, 140), font=font(30), anchor="mm")
        im.save(p, quality=80)
    return
    ext = os.path.join(ROOT, "assets", "exterior.jpg")
    if not os.path.exists(ext):
        im = Image.new("RGB", (2400, 1600), (90, 92, 88)); d = ImageDraw.Draw(im)
        for i in range(0, 1600, 8): d.line([(0, i), (2400, i)], fill=(90 + i // 40, 92 + i // 40, 88 + i // 40))
        d.text((1200, 800), "exterior placeholder", fill=(230, 230, 230), font=font(80), anchor="mm")
        im.save(ext, quality=82)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--ledger", default=os.path.join(ROOT, "..", "ledger", "sharehouse_ledger.xlsx"))
    a.add_argument("--floorplan", default=os.path.join(ROOT, "..", "floorplan", "floorplan.svg"))
    a.add_argument("--placeholders", action="store_true")
    o = a.parse_args()
    photos, skipped = load_photos(o.ledger)
    with open(os.path.join(ROOT, "js", "photos.js"), "w", encoding="utf-8") as f:
        f.write("/* tools/build.py が台帳から生成。手で編集しない */\nwindow.SHARCHIVE_PHOTOS = ")
        json.dump(photos, f, ensure_ascii=False, separators=(",", ":"))
        f.write(";\n")
    idx = os.path.join(ROOT, "index.html"); html = open(idx, encoding="utf-8").read()
    html = re.sub(r"<!--FLOORPLAN:START-->.*?<!--FLOORPLAN:END-->",
                  lambda m: "<!--FLOORPLAN:START-->\n" + floorplan_svg(o.floorplan) + "\n<!--FLOORPLAN:END-->", html, flags=re.S)
    open(idx, "w", encoding="utf-8").write(html)
    if o.placeholders: placeholders(photos)
    missing = [p["file"] for p in photos if not os.path.exists(os.path.join(ROOT, "photos", p["file"]))]
    print(f"photos: {len(photos)} 公開 / {len(skipped)} 除外 / 画像なし {len(missing)}")

if __name__ == "__main__":
    main()
