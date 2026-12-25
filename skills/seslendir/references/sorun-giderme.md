# Sorun giderme

| Belirti | Neden ve çözüm |
|---|---|
| VoiceStudio'ya ulaşılamıyor | Program kapalı. Kullanıcı kendi kısayolundan açsın, sonra aynı komutu çalıştır. |
| İlk parça 5 dakikadan uzun sürüyor | Model ilk kez yükleniyor. `http://localhost:3900/system/logs` içinde "Loaded VoxCPM2Model" satırını ara. |
| Çok yavaş | Ekran kartını başka program kullanıyor olabilir (`nvidia-smi`). Şarjın takılı olduğunu kontrol et. |
| Sesin sonunda anlamsız mırıltı ya da kesilme | Uzun metinde oluyor. `metin_cikar.py` 280 karakterde böler; plan elle yazıldıysa parçaları kısalt. |
| `asr_model_missing` | Kontrol modeli kurulu değil, `kurulum.md` dosyasına bak. |
| "ş, ğ, ı" bozuk okunuyor | Metin UTF-8 gitmiyor. İsteği elle `curl` ile gönderme, `uret.py` kullan. |
| "Klip ... Motor, transkript olmadan en fazla 75'i kabul eder" | Kayıt çok uzun. 20-30 saniyelik temiz bir bölüm kullan. |
| Mikrofon ses almıyor | Windows ses ayarlarında giriş aygıtı sessize alınmış olabilir. |
| Parçalar arasında ton farkı | Parçalar farklı seed ile üretilmiş. `--sadece AD --tohumlar 7` ile tek seed dene. |
