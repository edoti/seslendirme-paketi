"""Plandaki metinleri VoiceStudio (VoxCPM2) ile seslendirir ve her parçayı yazıya dökerek kontrol eder.

  python uret.py --plan plan.json --profil ayse --cikti sesler --ilk 1
  python uret.py --plan plan.json --profil ayse --cikti sesler
  python uret.py --plan plan.json --profil ayse --cikti sesler --sadece 03-Sahne-3_02 --tohumlar 7,99

Kaldığı yerden devam eder. Metin, profil veya stil değişirse yalnızca etkilenen dosyalar yenilenir.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from turkce import karsilastir  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
sys.stderr.reconfigure(encoding="utf-8")
B = "http://localhost:3900"


def gonder(yol, alanlar, ses=None):
    # Alanlar UTF-8 olarak elle kuruluyor: komut satırından geçince Türkçe harfler bozuluyor.
    s, d = uuid.uuid4().hex, b""
    for k, v in alanlar.items():
        d += f'--{s}\r\nContent-Disposition: form-data; name="{k}"\r\nContent-Type: text/plain; charset=utf-8\r\n\r\n{v}\r\n'.encode()
    if ses:
        d += f'--{s}\r\nContent-Disposition: form-data; name="audio"; filename="a.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode()
        d += Path(ses).read_bytes() + b"\r\n"
    d += f"--{s}--\r\n".encode()
    r = urllib.request.Request(B + yol, d, {"Content-Type": "multipart/form-data; boundary=" + s})
    return urllib.request.urlopen(r, timeout=1800).read()


def sure(f):
    with wave.open(str(f)) as w:
        return w.getnframes() / w.getframerate()


def ozet(*x):
    return hashlib.sha256("\0".join(map(str, x)).encode()).hexdigest()[:16]


def yaz(yol, veri):
    t = Path(str(yol) + ".yeni")
    t.write_bytes(veri) if isinstance(veri, bytes) else t.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(t, yol)


def parca_uret(metin, pid, stil, tohumlar, onbellek):
    """Birebir okunan ilk denemeyi, yoksa en yakınını döndürür."""
    en = None
    for t in tohumlar:
        f = onbellek / f"{ozet(metin, pid, stil, t)}.wav"
        kayit = f.with_suffix(".json")
        if not f.exists():
            yaz(f, gonder("/generate", {"text": metin, "profile_id": pid, "language": "Turkish", "seed": t,
                                        "engine": "voxcpm2", "instruct": stil}))
        if kayit.exists():
            duyulan = json.loads(kayit.read_text(encoding="utf-8"))["duyulan"]
        else:
            duyulan = json.loads(gonder("/transcribe", {"language": "tr", "mode": "reference"}, f))["text"]
            yaz(kayit, {"metin": metin, "tohum": t, "duyulan": duyulan})
        ayni, oran, son, fark = karsilastir(metin, duyulan)
        hiz = len(metin) / max(sure(f), .1)
        hiz_ok = len(metin) < 40 or 8 < hiz < 22  # dışındaysa mırıltı ya da kesilme var
        if not hiz_ok:
            fark = fark + [f"olağandışı hız ({hiz:.0f} harf/sn)"]
        puan = (ayni and hiz_ok, min(oran, son) - (0 if hiz_ok else .3))
        if en is None or puan > en[0]:
            en = (puan, f, fark, oran)
        if en[0][0]:
            break
    return en[1:]


def birlestir(dosyalar, aralar, hedef):
    t = Path(str(hedef) + ".yeni")
    o = None
    for f, ara in zip(dosyalar, aralar):
        with wave.open(str(f)) as w:
            if o is None:
                o, bicim = wave.open(str(t), "wb"), w.getparams()[:3]
                o.setparams(w.getparams())
            if w.getparams()[:3] != bicim:
                raise RuntimeError("parçaların ses biçimi farklı")
            o.writeframes(w.readframes(w.getnframes()) + b"\0" * (bicim[0] * bicim[1] * int(bicim[2] * ara)))
    o.close()
    os.replace(t, hedef)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--plan", required=True)
    a.add_argument("--profil", required=True, help="ses profilinin adı ya da kimliği")
    a.add_argument("--cikti", required=True)
    a.add_argument("--stil", default=str(Path(__file__).parent.parent / "assets" / "stil-enerjik.txt"))
    a.add_argument("--tohumlar", default="42,7,123")
    a.add_argument("--ilk", type=int, help="yalnızca ilk N dosya")
    a.add_argument("--sadece", help="yalnızca bu dosyalar (virgülle), hazır olsa da yeniden seçilir")
    o = a.parse_args()

    plan = json.loads(Path(o.plan).read_text(encoding="utf-8"))
    stil = Path(o.stil).read_text(encoding="utf-8-sig").strip()
    tohumlar = [int(x) for x in o.tohumlar.split(",")]
    try:
        profiller = json.loads(urllib.request.urlopen(B + "/profiles", timeout=20).read())
    except OSError:
        sys.exit("HATA: VoiceStudio'ya ulaşılamıyor. Program açık mı?")
    uyan = [p for p in profiller if o.profil == p["id"]] or [p for p in profiller if o.profil.lower() == p["name"].lower()]
    if len(uyan) != 1:
        sys.exit(f"HATA: '{o.profil}' için {len(uyan)} profil bulundu. Var olanlar: " + ", ".join(f"{p['name']} ({p['id']})" for p in profiller))
    pid = uyan[0]["id"]

    cikti = Path(o.cikti)
    onbellek = cikti / ".parcalar"
    onbellek.mkdir(parents=True, exist_ok=True)
    durum_yolu = onbellek / "durum.json"
    durum = json.loads(durum_yolu.read_text(encoding="utf-8")) if durum_yolu.exists() else {}
    if o.sadece:
        istenen = [x.strip().removesuffix(".wav") for x in o.sadece.split(",")]
        yok = set(istenen) - {d["ad"] for d in plan}
        if yok:
            sys.exit("HATA: planda yok: " + ", ".join(sorted(yok)))
        plan = [d for d in plan if d["ad"] in istenen]
    plan = plan[:o.ilk]
    hata = 0
    for i, d in enumerate(plan, 1):
        hedef = cikti / (d["ad"] + ".wav")
        imza = ozet(json.dumps(d["parcalar"], ensure_ascii=False), pid, stil)
        if hedef.exists() and not o.sadece and durum.get(d["ad"], {}).get("imza") == imza:
            print(f"[{i}/{len(plan)}] {d['ad']}: zaten hazır")
            continue
        t0 = time.time()
        try:
            sec = [parca_uret(m, pid, stil, tohumlar, onbellek) for m, _ in d["parcalar"]]
            birlestir([s[0] for s in sec], [x[1] for x in d["parcalar"]], hedef)
        except (OSError, KeyError, ValueError, RuntimeError, wave.Error) as e:
            hata += 1
            ek = e.read().decode("utf-8", "replace")[:300] if isinstance(e, urllib.error.HTTPError) else ""
            print(f"[{i}/{len(plan)}] {d['ad']}: HATA {e} {ek}")
            if isinstance(e, urllib.error.URLError) and not isinstance(e, urllib.error.HTTPError):
                sys.exit("HATA: VoiceStudio bağlantısı koptu. Programı açıp aynı komutu yeniden çalıştırın, kaldığı yerden sürer.")
            continue
        fark = [x for s in sec for x in s[1]]
        durum[d["ad"]] = {"imza": imza, "sure": round(sure(hedef), 1), "fark": fark}
        yaz(durum_yolu, durum)
        print(f"[{i}/{len(plan)}] {d['ad']}: HAZIR {sure(hedef):.0f} sn ses, {(time.time() - t0) / 60:.1f} dk sürdü"
              + (" | DİNLE: " + "; ".join(fark) if fark else " | metinle birebir"))
    hazir = [d["ad"] for d in plan if (cikti / (d["ad"] + ".wav")).exists() and d["ad"] in durum]
    top = sum(durum[x]["sure"] for x in hazir)
    print(f"\nBİTTİ: {len(hazir)}/{len(plan)} dosya, {int(top // 60)} dk {int(top % 60)} sn, {hata} hata")
    for x in hazir:
        if durum[x]["fark"]:
            print(f"DİNLENECEK {x}: {'; '.join(durum[x]['fark'])}")
    sys.exit(1 if hata else 0)


if __name__ == "__main__":
    main()
