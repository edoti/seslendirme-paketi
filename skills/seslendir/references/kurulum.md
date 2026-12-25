# Kurulum

Kullanıcıyla sırayla ilerle, her adımdan sonra `kontrol.py` çalıştır.

## Gereksinimler

- Windows 10/11
- En az 8 GB bellekli NVIDIA ekran kartı (denenen: RTX 4070 Laptop, 8 GB)
- Program ve modeller için yaklaşık 20 GB boş disk

Ekran kartı uygun değilse indirme başlatma, durumu söyle.

## VoiceStudio

1. Resmî kurulum adımları: https://github.com/debpalash/VoiceStudio (docs/install). Sayfayı oku, güncel adımları izle.
2. Kurulum dosyasını yalnızca bu deponun Releases bölümünden, kullanıcının onayıyla indir. SHA256SUMS yayımlanmışsa karşılaştır.
3. Programı **kullanıcı** kendi kısayolundan açsın ve ilk kurulumu tamamlasın. Lisans ve veri paylaşımı seçimleri ona ait.

## Modeller

Kullanıcı VoiceStudio'daki Model Catalogue ekranından kurar:

| Model | Boyut | Görevi |
|---|---|---|
| VoxCPM2 (`openbmb/VoxCPM2`) | yaklaşık 5 GB | Seslendirme |
| Whisper large-v3-turbo (`deepdml/faster-whisper-large-v3-turbo-ct2`) | yaklaşık 1,6 GB | Kontrol |

VoxCPM2 ayrı bir motor olarak kurulur: önce motoru, sonra model dosyalarını indir. Programın varsayılan motoru OmniVoice'un Türkçesi zayıf ve lisansı ticari kullanıma kapalı, bu yüzden kullanılmıyor.

## Ses profili

1. `assets/okuma-metni.txt` içindeki metni kullanıcıya göster.
2. Sessiz ve yankısız bir odada, mikrofona 15-20 cm uzaktan, istediği tonda okusun. Model tonu da taklit eder.
3. Kayıt 20-30 saniye olsun. Transkript yazılmadan 75 saniyeden uzun kayıt kabul edilmiyor, uzun kayıt sonucu da iyileştirmiyor.
4. VoiceStudio'da yeni ses profili oluştursun, kaydı eklesin ve transkript alanına **okuduğu metnin aynısını** yapıştırsın. Metin ile ses uyuşmazsa klon bozulur.
5. Dili Türkçe seçip profile kısa bir ad versin.
