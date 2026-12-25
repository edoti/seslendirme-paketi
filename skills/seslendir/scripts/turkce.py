"""Türkçe metni okunuşa çevirme ve karşılaştırma yardımcıları."""
import difflib
import re

BIR = ["", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"]
ON = ["", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan"]
SIRA = {"bir": "birinci", "iki": "ikinci", "üç": "üçüncü", "dört": "dördüncü", "beş": "beşinci",
        "altı": "altıncı", "yedi": "yedinci", "sekiz": "sekizinci", "dokuz": "dokuzuncu", "on": "onuncu",
        "yirmi": "yirminci", "otuz": "otuzuncu", "kırk": "kırkıncı", "elli": "ellinci", "altmış": "altmışıncı",
        "yetmiş": "yetmişinci", "seksen": "sekseninci", "doksan": "doksanıncı", "yüz": "yüzüncü",
        "bin": "bininci", "milyon": "milyonuncu", "milyar": "milyarıncı", "sıfır": "sıfırıncı"}
HARF = dict(zip("ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZQWX",
                "a be ce çe de e fe ge ğe he ı i je ke le me ne o ö pe re se şe te u ü ve ye ze kü ve iks".split()))
BUYUK = "A-ZÇĞİÖŞÜ"
KUCUK = "a-zçğıöşüâîû"


def sayi(n):
    n = int(n)
    if n == 0:
        return "sıfır"
    if n >= 10 ** 12:
        return " ".join(sayi(c) for c in str(n))
    parca = []
    for deger, ad in ((10 ** 9, "milyar"), (10 ** 6, "milyon"), (1000, "bin"), (1, "")):
        k, n = divmod(n, deger)
        if not k:
            continue
        if not (ad == "bin" and k == 1):
            y, o, b = k // 100, k // 10 % 10, k % 10
            parca += [BIR[y] if y > 1 else "", "yüz" if y else "", ON[o], BIR[b]]
        parca.append(ad)
    return " ".join(x for x in parca if x)


def sira(n):
    s = sayi(n).split()
    s[-1] = SIRA[s[-1]]
    return " ".join(s)


def harfle(k):
    return " ".join(HARF.get(c, c) for c in k)


def sayilari_oku(t):
    # FB.8.7.1 gibi kodlar
    t = re.sub(rf"\b([{BUYUK}]{{1,5}})((?:\.\d+)+)\b",
               lambda m: harfle(m[1]) + " " + " ".join(sayi(x) for x in m[2].strip(".").split(".")), t)
    t = re.sub(r"\b\d{1,3}(?:\.\d{3})+\b", lambda m: m[0].replace(".", ""), t)      # 1.250
    t = re.sub(r"%\s*(?=\d)", "yüzde ", t)
    t = re.sub(r"\b(\d+),(\d+)\b", lambda m: f"{sayi(m[1])} virgül {' '.join(['sıfır'] * (len(m[2]) - len(m[2].lstrip('0'))))} {sayi(m[2]) if int(m[2]) else ''}", t)
    t = re.sub(r"\b(\d{1,2})[.:](\d{2})\b'?", lambda m: f"{sayi(m[1])} {sayi(m[2])}", t)  # 14.30
    t = re.sub(rf"\b(\d+)\.(?=\s+[{KUCUK}])", lambda m: sira(m[1]), t)                  # 8. sınıf
    t = re.sub(r"(?<=\d)\s*[-–]\s*(?=\d)", " ", t)
    t = re.sub(rf"\b(\d+)'(?=[{KUCUK}])", lambda m: sayi(m[1]), t)                      # 28'i
    t = re.sub(r"\d+", lambda m: sayi(m[0]), t)
    return t


def okunus(t, sozluk=None):
    """Belgedeki yazıyı modelin okuyacağı metne çevirir."""
    t = t.replace("’", "'").replace("‘", "'").replace("…", "...").replace("\u00a0", " ")
    for a, b in (sozluk or {}).items():
        t = re.sub(rf"(?<!\w){re.escape(a)}(?!\w)", lambda m: b, t)
    # "... kullanırım." diyerek -> kullanırım, diyerek
    t = re.sub(rf"(?<!\.)\.[”\"](?=\s+[{KUCUK}])", ",", t)
    t = re.sub(r"[“”\"«»*_]", "", t)
    t = re.sub(r"^\s*[•\-–—]\s+", "", t)
    return re.sub(r"\s+", " ", sayilari_oku(t)).replace(" ,", ",").strip()


def _sade(t, kisaltma):
    t = t.replace("’", "'").replace("…", "...")
    t = re.sub(rf"\b(?:[{BUYUK}]\.){{2,}}", lambda m: m[0].replace(".", ""), t)          # M.E.B.
    if kisaltma:
        t = re.sub(rf"\b[{BUYUK}]{{2,5}}\b", lambda m: harfle(m[0]), t)
    t = sayilari_oku(t).replace("İ", "i").replace("I", "ı").lower()
    for a, b in (("â", "a"), ("î", "i"), ("û", "u")):
        t = t.replace(a, b)
    return re.sub(r"\bzeka ile\b", "zekayla", t)


def karsilastir(metin, duyulan):
    """(birebir_mi, benzerlik, son_benzerligi, fark_listesi)"""
    en = None
    for k in (False, True):
        a, b = _sade(metin, k), _sade(duyulan, k)
        x, y = re.sub(r"[\W_]", "", a), re.sub(r"[\W_]", "", b)
        oran = difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
        son = difflib.SequenceMatcher(None, x[-14:], y[-14:], autojunk=False).ratio()
        if en is None or oran > en[1]:
            en = (x == y, oran, son, a, b)
    p, q = (re.sub(r"[^\w\s]", "", s).split() for s in en[3:])
    fark = [f"'{' '.join(p[i:j])}' -> '{' '.join(q[k:l])}'"
            for tag, i, j, k, l in difflib.SequenceMatcher(None, p, q, autojunk=False).get_opcodes()
            if tag != "equal" and "".join(p[i:j]) != "".join(q[k:l])]
    return en[0], en[1], en[2], [] if en[0] else fark
