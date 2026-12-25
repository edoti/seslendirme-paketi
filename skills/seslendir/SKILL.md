---
name: seslendir
description: Türkçe metinleri, senaryoları ve Word belgelerini kullanıcının klonlanmış sesiyle seslendirir (bilgisayarda çalışan VoiceStudio ve VoxCPM2 ile), her sesi yazıya döküp metinle karşılaştırır. Kullanıcı "bu metni seslendir", "sesimle oku", "anlatıcı metnini seslendir", "dış ses üret", "sesimi klonlamak istiyorum" dediğinde ya da üretilmiş bir seste yanlış okunan kelimeyi düzeltmek istediğinde kullan. Sesi yazıya dökme, müzik üretme veya İngilizce seslendirme için kullanma.
---

# Seslendir

Bir metni, VoiceStudio'daki klonlanmış bir sesle parça parça seslendirir. Her parça yazıya dökülür, metinle uyuşmazsa başka bir seed ile yeniden denenir. Her şey kullanıcının bilgisayarında çalışır.

Kullanıcı teknik biri olmayabilir. Türkçe, kısa ve sade yaz; komutları ona bırakma, kendin çalıştır.

Aşağıdaki `BETIK`, bu dosyanın yanındaki `scripts` klasörünün tam yoludur. Betikler yalnızca Python 3.9+ ister, ek paket gerekmez. `python` yoksa VoiceStudio'nun kendi Python'u kullanılabilir: `%APPDATA%\VoiceStudio\runtime\.python\cpython-*\python.exe`.

## 1. Hazırlığı kontrol et

```
python BETIK/kontrol.py
```

"EKSİK" çıkarsa `references/kurulum.md` dosyasını oku ve kullanıcıyı adım adım yönlendir.

- **VoiceStudio'yu sen başlatma, kullanıcıdan açmasını iste.** Claude masaüstü uygulamasından başlatılınca AppData klasörü sanallaşıyor ve kurulum bozuluyor.
- Modeller birkaç GB. İndirmeden önce boyutu söyle ve onay al.
- Lisans kabulünü kullanıcı kendisi yapar.

## 2. Ses profilini belirle

Kullanıcı profil adı verdiyse onu kullan. Birden fazla profil varsa sor. Yeni ses klonlanacaksa `references/kurulum.md` içindeki "Ses profili" bölümünü izle.

Ses başka birine aitse o kişinin izni olup olmadığını bir kez sor. İzin yoksa o sesle üretme: klon, kişinin söylemediği şeyleri söylemiş gibi gösterebilir.

## 3. Metni çıkar

Önce belgenin yapısına bak:

```
python BETIK/metin_cikar.py "belge.docx" --liste
```

- Senaryo tablolarında okunacak sütunu başlığından seç (ör. "Anlatıcı metni", "Dış ses"). Hangisi olduğu belli değilse sor.
- Tablosuz belgede `--sutun` verme; her başlık bir ses dosyası olur.
- PDF ya da başka biçimleri önce UTF-8 `.txt` dosyasına çevir. Bölümleri `# Başlık` satırıyla ayır.

```
python BETIK/metin_cikar.py "belge.docx" --sutun "Anlatıcı metni" --plan "CIKTI/plan.json"
```

Çıktıdaki metni baştan sona oku. Sayılar, "8. sınıf" gibi sıra sayıları ve "FB.8.7.1" gibi kodlar okunuşa kendiliğinden çevrilir. Kısaltmalar çevrilmez; yanlış okunacak gibi duranlar için bir sözlük dosyası yazıp `--sozluk` ile ver: `{"MEB": "me be", "vb.": "ve benzeri"}`.

Metindeki yazım ya da anlam hatasını kendiliğinden düzeltme, kullanıcıya sor. Atlanan tablo ve satırları da söyle.

## 4. Önce tek dosya üret

```
python BETIK/uret.py --plan "CIKTI/plan.json" --profil "ad" --cikti "CIKTI" --ilk 1
```

Arka planda çalıştır; modelin ilk yüklenmesi birkaç dakika sürebilir. Dosya çıkınca kullanıcıya gönder, sesi ve tonu beğenip beğenmediğini sor. Uzun iş saatler sürebildiği için yanlış tonla hepsini üretmek pahalıya gelir. Kullanıcı beklemeden devam etmeni istediyse sormadan sürdür.

Başka bir ton istenirse `assets/stil-enerjik.txt` dosyasını çıktı klasörüne kopyala, değiştir ve `--stil` ile ver. Talimatı Türkçe yaz, net telaffuz ve soru tonlaması cümlelerini koru.

## 5. Hepsini üret

Aynı komutu `--ilk 1` olmadan, arka planda çalıştır. 1 dakikalık ses, 8 GB'lık bir dizüstü ekran kartında yaklaşık 10-15 dakika sürer; `metin_cikar.py` tahmini ses süresini yazar. Kullanıcıya şunları söyle:

- VoiceStudio ve bilgisayar açık, kapak kaldırılmış, şarj takılı kalsın.
- VoiceStudio'da aynı anda başka ses üretmesin.
- Yarıda kesilirse biten dosyalar kaybolmaz, aynı komut kaldığı yerden sürer.

Aynı anda ikinci bir üretim başlatma, ekran kartı belleği yetmez. Kullanıcı her dosyada haber isterse çıktıdaki `HAZIR`, `HATA` ve `BİTTİ` satırlarını izle.

## 6. Sonucu bildir

Dosya sayısını, toplam süreyi, klasörü ve `DİNLENECEK` satırlarını yaz. Bu satırlardaki farklar kesin hata değildir, yazıya döken model de yanlış duyabilir. Kontrolün kelimeleri yakaladığını, tonlama ve vurguyu ölçmediğini belirt; sesi dinlemiş gibi konuşma.

## Düzeltme

Kullanıcı yanlış okunan bir yer söylerse yalnızca o dosyayı yenile:

1. **Başka seed dene:** `--sadece 03-Sahne-3_02 --tohumlar 7,99,2024`
2. **Olmazsa okunuşu yaz:** plan dosyasındaki kelimeyi söylendiği gibi değiştir ("KVKK" → "ka ve ka ka" gibi), sonra 5. adımdaki komutu yeniden çalıştır. Yalnızca değişen dosya üretilir. Kontrol yeni yazılışla karşılaştırdığı için fark gösterebilir.

Diğer sorunlar için `references/sorun-giderme.md` dosyasına bak.
