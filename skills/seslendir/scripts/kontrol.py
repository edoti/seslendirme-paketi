"""VoiceStudio hazır mı? Eksikleri ve ses profillerini listeler."""
import json
import shutil
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
B = "http://localhost:3900"


def al(yol):
    return json.loads(urllib.request.urlopen(B + yol, timeout=20).read())


def main():
    if shutil.which("nvidia-smi"):
        r = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True)
        print("Ekran kartı:", r.stdout.strip() or "okunamadı")
    else:
        print("UYARI: NVIDIA ekran kartı bulunamadı. Üretim çok yavaş olur ya da hiç çalışmaz.")
    try:
        h = al("/health")
    except OSError:
        sys.exit("EKSİK: VoiceStudio kapalı ya da kurulu değil. Kullanıcı programı kendi kısayolundan açmalı.")
    print(f"VoiceStudio {h.get('version', '?')} açık, aygıt: {h.get('device', '?')}")
    m = al("/models")
    kurulu = [x for x in (m.get("models", m) if isinstance(m, dict) else m) if x.get("installed")]
    eksik = False
    if any("voxcpm2" in x["repo_id"].lower() for x in kurulu):
        print("VoxCPM2: kurulu")
    else:
        eksik = True
        print("EKSİK: VoxCPM2 modeli (openbmb/VoxCPM2, yaklaşık 5 GB)")
    asr = [x["repo_id"] for x in kurulu if str(x.get("role", "")).upper() == "ASR"]
    if any("large-v3" in x for x in asr):
        print("Kontrol modeli: kurulu")
    else:
        eksik = True
        print("EKSİK: Kontrol modeli (deepdml/faster-whisper-large-v3-turbo-ct2, yaklaşık 1,6 GB)")
    ps = [p for p in al("/profiles") if not p.get("is_demo")]
    print("Ses profilleri:")
    for p in ps:
        print(f"  - {p['name']} (kimlik {p['id']}, kayıt metni {'var' if p.get('ref_text') else 'YOK'})")
    if not ps:
        eksik = True
        print("  EKSİK: hiç ses profili yok")
    print("SONUÇ:", "eksik var" if eksik else "hazır")
    sys.exit(1 if eksik else 0)


if __name__ == "__main__":
    main()
