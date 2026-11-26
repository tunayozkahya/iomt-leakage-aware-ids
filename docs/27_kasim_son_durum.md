# BİL718 — 27 Kasım 2026 kapanış durumu

## Bu ZIP'de somut olarak bulunanlar

- Araştırma protokolü ve AS1–AS3; sabit modeller/dataset rolleri.
- CSV keşfi, veri denetimi, tekrarlı satır ve train/test grup çakışması kodları.
- Üç bölme (train/validation/test) için çakışma kontrol yardımcıları ve şüpheli sütunlar için güvenlik kapısı.
- WUSTL-EHMS-2020 resmî veri indirme komutu ve PDF'leri doğrulanmış eşlemeyle güvenli adlandırma aracı.
- Sentetik veri ile çalışan **20 otomatik test** (27 Kasım çalışma ortamı doğrulaması); gerçek veri sonucu yok.
- Akademik Word belgesi (ZIP üst klasörü), ölçütler/önerilen pratik önem marjları, takvim, yapay zekâ kullanım beyanı.

## Kullanıcı / Codex / Antigravity eylemi gerekiyor — bitmiş sayılmıyor

1. **GitHub:** PRIVATE depo, doğrulanmış URL ve commit; hocanın doğru hesabına collaborator daveti ve davet durumu; `github.txt`'yi gerçek URL ile doldurmak.
2. **Veriler:** CICIoMT2024 için UNB resmî kayıt/indirme; WUSTL için `scripts/02_wustl_resmi_indir.py` internetli kullanıcı bilgisayarında çalıştırılmalı. İndirme kayıtları boyut ve SHA-256 içermeli.
3. **Veri kartı:** gerçek CSV başlıkları, sınıf/normal satır sayısı, tekrarlı kayıtlar, eğitim/test çakışması; 4 Aralık'a kadar tam rapor. Şu an yalnız sentetik demo var.
4. **PDF'ler:** 19 makalenin PDF'leri yüklenmediği için dosya adlarını burada değiştiremiyoruz; özellikle `ALKHAT~1.PDF`. Araç mevcut; kullanıcı klasöründe yedek alıp çalıştırılmalı.
5. **Wang ve Yempally:** Erişilebilir yayıncı kayıtları ile sınırlı kontrol yapıldı; Wang'ın dört veri setinden iki adı, Yempally'nin özel veri kaynağı ek tam metin doğrulaması bekliyor. Doğrulanmayan özel adlar tahmin edilmedi.
6. **Kaynakça:** 26 künye APA 7 düzenine getirildi, ancak makalelerin 19 özgün PDF'i ile satır satır tam metin kontrolü yapılmış değildir.
7. **Sözlü hazırlık:** Rahaman (2026), Tawfik (2026), Palaniappan ve Sengan (2026, özellik seçimi) üçlüsünü araştırmacının PDF'lerden çalışıp anlatması gerekir.

## Kritik sınırlar

- 20 başarılı test, testlerin **kendi kapsamını** destekler; gerçek veri/düşük FPR ya da model eğitimi sonucu değildir.
- `src/split_guards.py` gerçek model ön işleme pipeline'ı değildir; fit işlemlerinin yalnız eğitimden öğrenildiği entegrasyon testi sonraki deney uygulamasında yazılmalıdır.
- Eşik marjları önceden önerilmiş adaylardır; istatistiksel anlamlılıkla eş tutulmaz ve kilitli testten önce dondurulmalıdır.
- `protokol-v1` etiketi, veri denetimi ve deney ayarları kesinleşmeden oluşturulmamalıdır.
