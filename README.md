# Seslendir

Türkçe metinleri ve senaryoları **kendi sesinizle** seslendiren bir Claude Code skill'i. Word belgenizi verirsiniz; Claude anlatıcı metnini ayırır, sesinizle okutur ve her sesi yazıya dökerek metinle karşılaştırır.

Ses üretimi kendi bilgisayarınızda yapılır, ses kaydınız internete gönderilmez. Claude ise metninizi okur; gizli belgelerde bunu dikkate alın.

## Kullanılan modeller

Bu skill iki yapay zekâ modeli kullanır:

| Model | Ne yapıyor? | Boyut | Lisans |
|---|---|---|---|
| [**VoxCPM2**](https://huggingface.co/openbmb/VoxCPM2) | Metni sizin sesinizle okur | Yaklaşık 5 GB | Apache 2.0, ticari kullanım serbest |
| [**Whisper large-v3-turbo**](https://huggingface.co/deepdml/faster-whisper-large-v3-turbo-ct2) | Çıkan sesi yazıya döker, metinle karşılaştırılır | Yaklaşık 1,6 GB | MIT, ticari kullanım serbest |

İkisi de [VoiceStudio](https://github.com/debpalash/VoiceStudio) programı içinde, **kendi bilgisayarınızda** çalışır. Bir kez indirilir; ses üretmek için ücret, kredi ya da abonelik gerekmez.

Claude ise işi yönetir: belgenizi okur, metni ayırır, üretimi başlatır ve sonucu size bildirir. Bu kısım Claude planınızın kullanım hakkından harcar, ses üretimi harcamaz.

## Neler gerekiyor?

- Windows 10 veya 11
- **En az 8 GB bellekli NVIDIA ekran kartı.** Görev Yöneticisi > Performans > GPU bölümünden bakabilirsiniz.
- Yaklaşık 20 GB boş disk alanı
- [Claude Code](https://claude.com/claude-code) ve Claude hesabı
- [Python 3.9 veya üstü](https://www.python.org/downloads/)
- [VoiceStudio](https://github.com/debpalash/VoiceStudio) (ücretsiz). Kurmadıysanız sorun değil, Claude size yol gösterir.

## Kurulum

Bir terminalde (PowerShell) şu iki komutu çalıştırın:

```powershell
claude plugin marketplace add edoti/seslendirme-paketi
```

```powershell
claude plugin install seslendir@seslendirme-paketi
```

Sonra Claude Code'da yeni bir oturum açıp şunu yazın:

> Seslendirme için bilgisayarım hazır mı, kontrol et.

Claude eksikleri söyler ve kurulumda size eşlik eder.

**Terminal kullanmak istemezseniz:** Bu sayfada **Code > Download ZIP** deyin, ZIP'i açın ve içindeki `skills\seslendir` klasörünü `C:\Users\KULLANICI_ADINIZ\.claude\skills\` klasörüne kopyalayın.

## Kullanım

> C:\Belgeler\senaryo.docx dosyasındaki anlatıcı metnini benim sesimle seslendir.

> 03-Sahne-3_02 dosyasında "yarın" kelimesini yanlış okumuş, düzelt.

> Sesimi klonlamak istiyorum, ne yapmam lazım?

## Ne kadar sürer?

RTX 4070 (8 GB) dizüstünde 1 dakikalık ses yaklaşık 10-15 dakikada üretiliyor. Uzun metinleri gece çalıştırabilirsiniz; yarıda kesilirse kaldığı yerden sürer.

## Bilmeniz gerekenler

### Lisanslar

Bu skill'in kullandığı iki modelde de ticari kullanım serbesttir. VoiceStudio'nun varsayılan modeli [OmniVoice](https://huggingface.co/k2-fsa/OmniVoice) ise CC BY-NC lisanslıdır, **ticari kullanımı yasaktır** ve bu skill onu kullanmaz.

> **⚠️ Dikkat:** VoiceStudio'nun kendi ekranından ses üretirseniz varsayılan olarak OmniVoice kullanılabilir. O sesleri reklam, satılan eğitim ya da müşteri işi gibi ticari işlerde kullanmayın. Ticari bir iş için VoxCPM2'nin seçili olduğundan emin olun.

[VoiceStudio](https://github.com/debpalash/VoiceStudio) programı AGPL-3.0 lisanslıdır ve ücretsizdir. Programın lisansı modelleri kapsamaz, her modelin kendi koşulları geçerlidir.

Bu bilgiler Aralık 2026'da kontrol edildi ve hukuki görüş değildir. Koşullar değişebilir; ticari kullanımdan önce yukarıdaki sayfalara bakın.

### Yapmayın

- **İzinsiz ses klonlamayın.** Yalnızca kendi sesinizi ya da açık iznini aldığınız birinin sesini kullanın. İzni yazılı almanızı ve sesin nerede kullanılacağını belirtmenizi öneririz.
- **Kimseyi taklit etmeyin.** VoxCPM2'yi başkasının yerine geçmek, dolandırmak veya yanlış bilgi yaymak için kullanmak model sayfasında kesin olarak yasaklanmıştır.
- **Ses kaydınızı ve ses profilinizi paylaşmayın.** Bunları alan biri sesinizi taklit edebilir.

### Yapın

- **Sesin yapay zekâyla üretildiğini belirtin.** VoxCPM2'yi geliştirenler de bunu istiyor. Örnek: "Bu videodaki seslendirme yapay zekâ ile üretilmiştir."
- **Yayımlamadan önce dinleyin.** Kontrol yanlış ve eksik kelimeleri yakalar; tonlama ve vurguyu ölçmez.
- **Okuttuğunuz metnin kullanım hakkının sizde olduğundan emin olun.**
