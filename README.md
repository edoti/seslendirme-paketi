# Seslendir

Türkçe metinleri ve senaryoları **kendi sesinizle** seslendiren bir Claude Code skill'i. Word belgenizi verirsiniz; Claude anlatıcı metnini ayırır, sesinizle okutur ve her sesi yazıya dökerek metinle karşılaştırır.

Ses üretimi kendi bilgisayarınızda yapılır, ses kaydınız internete gönderilmez. Claude ise metninizi okur; gizli belgelerde bunu dikkate alın.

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

- Yalnızca **kendi sesinizi** ya da **açık iznini aldığınız** birinin sesini klonlayın.
- Dinleyicilere sesin yapay zekâyla üretildiğini belirtmeniz iyi olur.
- Kontrol, yanlış ve eksik kelimeleri yakalar; tonlama ve vurguyu ölçmez. Yayımlamadan önce dinleyin.
- Ses kaydınızı ve VoiceStudio profilinizi başkalarıyla paylaşmayın.

VoiceStudio ve modeller bu paketin parçası değildir, kendi lisansları geçerlidir.
