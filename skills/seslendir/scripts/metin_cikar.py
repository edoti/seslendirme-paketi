"""Belgeden (docx, txt, md) seslendirme planı çıkarır.

  python metin_cikar.py belge.docx --liste
  python metin_cikar.py belge.docx --sutun "Anlatıcı metni" --plan plan.json
  python metin_cikar.py metin.txt --plan plan.json
"""
import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from turkce import okunus  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SINIR = 280  # daha uzun parçalarda model sona mırıltı ekleyebiliyor ya da cümleyi kesiyor


def yazi(p):
    return "".join(x.text or "" if x.tag == W + "t" else "\n" if x.tag == W + "br" else " " if x.tag == W + "tab" else ""
                   for x in p.iter())


def kucult(s):
    return s.replace("İ", "i").replace("I", "ı").lower().strip()


def dosya_adi(s):
    s = re.split(r"[.:!?](?:\s|$)", re.sub(r"^\s*\d+[.)]\s*", "", s))[0]
    s = s.translate(str.maketrans("çğıöşüÇĞİÖŞÜâîû", "cgiosuCGIOSUaiu"))
    return re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:30].strip("-") or "Bolum"


def docx_oku(yol):
    """('baslik', yazı) | ('p', yazı) | ('tablo', [[hücre]]) akışı"""
    with zipfile.ZipFile(yol) as z:
        govde = ET.fromstring(z.read("word/document.xml")).find(W + "body")
        adlar = {}
        if "word/styles.xml" in z.namelist():
            for s in ET.fromstring(z.read("word/styles.xml")).iter(W + "style"):
                n = s.find(W + "name")
                adlar[s.get(W + "styleId")] = (n.get(W + "val") if n is not None else "").lower()
    for e in govde:
        if e.tag == W + "p" and yazi(e).strip():
            st = e.find(f"{W}pPr/{W}pStyle")
            ad = adlar.get(st.get(W + "val"), "") if st is not None else ""
            yield ("baslik" if re.search(r"heading|başlık|title", ad) else "p", yazi(e).strip())
        elif e.tag == W + "tbl":
            yield ("tablo", [["\n".join(yazi(p) for p in c.iter(W + "p")).strip() for c in r.findall(W + "tc")]
                             for r in e.findall(W + "tr")])


def duz_oku(yol):
    ham = Path(yol).read_bytes()
    try:
        t = ham.decode("utf-8-sig")
    except UnicodeDecodeError:
        t = ham.decode("cp1254")
    for blok in re.split(r"\n\s*\n", t.replace("\r\n", "\n")):
        satirlar = []
        for s in blok.split("\n"):
            m = re.match(r"\s*#{1,6}\s+(.*)", s)
            if m:
                if satirlar:
                    yield ("p", " ".join(satirlar))
                    satirlar = []
                yield ("baslik", m[1])
            elif s.strip():
                satirlar.append(s.strip())
        if satirlar:
            yield ("p", " ".join(satirlar))


def parcala(paragraflar):
    out = []
    for p in paragraflar:
        cur = ""
        for s in re.split(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ])", p):
            while len(s) > SINIR * 1.5:  # çok uzun tek cümle: virgülden böl
                k = max(s.rfind(x, 60, SINIR) for x in (", ", "; ", ": "))
                k = k + 1 if k > 0 else s.rfind(" ", 0, SINIR)
                if k <= 0:
                    break
                if cur:
                    out.append([cur, .35])
                    cur = ""
                out.append([s[:k].strip(), .15])
                s = s[k:].strip()
            if cur and len(cur) + len(s) > SINIR:
                out.append([cur, .35])
                cur = s
            else:
                cur = (cur + " " + s).strip()
        if cur:
            out.append([cur, .7])
    i = 0
    while i < len(out) - 1:  # çok kısa parça tek başına kararsız okunuyor
        if len(out[i][0]) < 45 and len(out[i + 1][0]) <= SINIR:
            out[i + 1][0] = out[i][0] + " " + out[i + 1][0]
            out.pop(i)
        else:
            i += 1
    if out:
        out[-1][1] = 0
    return out


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("belge")
    a.add_argument("--liste", action="store_true", help="belgenin yapısını göster, dosya yazma")
    a.add_argument("--sutun", help="tabloda okunacak sütunun başlığı")
    a.add_argument("--plan", help="yazılacak plan dosyası (.json)")
    a.add_argument("--sozluk", help='okunuş sözlüğü (.json): {"MEB": "me be"}')
    o = a.parse_args()
    if Path(o.belge).suffix.lower() not in (".docx", ".txt", ".md"):
        sys.exit("HATA: Yalnızca .docx, .txt ve .md okunabiliyor.")
    akis = list(docx_oku(o.belge) if o.belge.lower().endswith(".docx") else duz_oku(o.belge))

    if o.liste:
        for tur, v in akis:
            if tur == "tablo":
                print(f"TABLO ({len(v)} satır) sütunlar: " + " | ".join(c.replace("\n", " ")[:40] for c in v[0]))
            else:
                print(("BAŞLIK: " if tur == "baslik" else "   metin: ") + v.replace("\n", " ")[:90])
        return
    if not o.plan:
        a.error("--plan gerekli")

    sozluk = json.loads(Path(o.sozluk).read_text(encoding="utf-8-sig")) if o.sozluk else {}
    bolumler, atlanan, baslik = [], [], ""
    if o.sutun:
        for tur, v in akis:
            if tur == "baslik":
                baslik = v
            elif tur == "tablo":
                ust = [kucult(c) for c in v[0]]
                k = next((i for i, c in enumerate(ust) if kucult(o.sutun) in c), None)
                if k is None:
                    atlanan.append("tablo: " + " | ".join(v[0])[:80])
                    continue
                satir = []
                for n, r in enumerate(v[1:], 1):
                    m = r[k] if k < len(r) else ""
                    if re.search(r"\w", m):
                        satir.append(m)
                    else:
                        atlanan.append(f"boş satır: {baslik[:40]} / {n}")
                if satir:
                    bolumler.append((baslik, satir))
    else:
        for tur, v in akis:
            if tur == "baslik":
                baslik = v
                bolumler.append((v, []))
            elif tur == "p":
                if not bolumler:
                    bolumler.append(("Metin", []))
                # başlıklı belgede her bölüm tek dosya olur
                if bolumler[-1][1]:
                    bolumler[-1][1][0] += "\n" + v
                else:
                    bolumler[-1][1].append(v)
            else:
                atlanan.append("tablo (sütun seçilmedi): " + " | ".join(v[0])[:80])
        bolumler = [b for b in bolumler if b[1]]

    plan = []
    for bi, (b, satirlar) in enumerate(bolumler):
        for si, m in enumerate(satirlar, 1):
            ps = [x for x in (okunus(p, sozluk) for p in m.split("\n")) if re.search(r"\w", x)]
            ad = f"{bi:02d}-{dosya_adi(b)}" + (f"_{si:02d}" if len(satirlar) > 1 or o.sutun else "")
            plan.append({"ad": ad, "parcalar": parcala(ps)})
    if not plan:
        sys.exit("HATA: Okunacak metin bulunamadı. Önce --liste ile belgenin yapısına bakın.")
    Path(o.plan).parent.mkdir(parents=True, exist_ok=True)
    Path(o.plan).write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    for d in plan:
        print(d["ad"])
        for t, _ in d["parcalar"]:
            print("    " + t)
    for x in atlanan:
        print("ATLANDI", x)
    kr = sum(len(t) for d in plan for t, _ in d["parcalar"])
    print(f"\n{len(plan)} dosya, {sum(len(d['parcalar']) for d in plan)} parça, tahmini ses: {kr / 17 / 60:.1f} dk")


if __name__ == "__main__":
    main()
