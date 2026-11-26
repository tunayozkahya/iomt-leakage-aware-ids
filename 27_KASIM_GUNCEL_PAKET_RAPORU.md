# 27 Kasım 2026 — Güncel paket aktarım ve test raporu

## Sonuç
Mevcut proje korundu. Python **3.11.5** ile bütün testler çalıştırıldı: **20 passed in 0.99s**. Başarısız test yok; düzeltme gerekmedi. GitHub işlemi, commit veya push yapılmadı.

Kaynak: `C:\Users\tunay\Projects\BIL718_GUNCEL\iomt-leakage-aware-ids`
Hedef: mevcut çalışma klasörünün içindeki `iomt-leakage-aware-ids` proje klasörü.

## Kontrollü aktarım
Paket dosyaları içerik bazında karşılaştırıldı. Eklenen 7 dosya:

- `src/split_guards.py`: train/validation/test çiftlerinde ortak özellik satırı ve grup kontrolleri; şüpheli özellikler için açık izin kontrolü.
- `tests/test_split_guards.py`: 7 yeni test.
- `tests/test_pdf_renamer.py`: 2 yeni test.
- `scripts/02_wustl_resmi_indir.py`: WUSTL veri indirme aracı.
- `scripts/03_pdf_adlandir.py`: varsayılanı ön izleme olan manifest tabanlı PDF adlandırma aracı.
- `docs/27_kasim_son_durum.md`
- `docs/sozlu_hazirlik.md`

Güncellenen 3 dosya:

- `README.md`: yeni araç açıklamaları ve paketteki 2–14 Aralık çalışma takvimi.
- `KOD_KONTROL_SONUC.txt`: güncel paketin 20 testlik özeti.
- `docs/27_kasim_teslim_kontrol.md`: yeni araç ve test maddeleri.

Eski belge sürümleri `results/paket_aktarim_20261127_014236/` altında yedeklendi. Aynı dizindeki `manifest.json`, önceki/sonraki SHA-256 değerlerini ve korunan dosyaların hash değerlerini içerir. Aktarılan dosyaların kaynakla aynı olduğu doğrulandı.

Önceden güçlendirdiğimiz `.gitignore`, önceki `27_KASIM_CODEX_TESLIM_RAPORU.md`, `github.txt`, mevcut CSV denetim kodu, ilk 11 test, deney ayarları, protokol, requirements ve CI dosyasından oluşan 12 dosyanın değişmediği SHA-256 ile doğrulandı. Önceki 11 testlik rapor tarihsel kayıt olarak korundu; bu rapor güncel test sonucudur. `.venv` yeniden kurulmadı, bağımlılıklar değişmedi. Üst paket klasöründeki Word belgesi ve diğer teslim belgeleri proje içine kopyalanmadı.

## Çalıştırılan doğrulamalar

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe scripts\01_veri_denetimi.py --train-dir examples\demo_train --test-dir examples\demo_test --label-column label --normal-label Benign --group-columns session_id --output-dir results\demo_guncel
```

Python 3.11.5; 20/20 test başarılı; derleme kontrolü başarılı. Dağılım: mevcut yardımcı testleri 5, mevcut entegrasyon testleri 6, yeni bölme kontrolleri 7, yeni PDF planlama testleri 2.
Sentetik örnek yeniden çalıştı: eğitim/test 4/3 satır; ortak benzersiz özellik satırı 1; ortak grup 2. Yeni çıktılar `results/demo_guncel/` altında; önceki demo çıktıları korundu. Bu sonuçlar gerçek CICIoMT2024 veya WUSTL-EHMS-2020 bulgusu değildir.

## Kapsam ve sınırlılıklar
Araştırma konusu, beş model, veri setlerinin ayrı analizi ve AS1–AS3 değişmedi. Model eğitimi, gerçek veri indirme, PDF yeniden adlandırma ve protokol-v1 etiketi oluşturma yapılmadı.
20 test yalnız mevcut test kapsamını doğrular. Yeni indirme aracının ağ erişimi, yönlendirme davranışı ve gerçek CSV yanıtı test edilmedi; PDF testleri planlama ve var olan hedefi koruma davranışını kapsar, gerçek PDF toplu yeniden adlandırma denemesi yapılmadı. Bölme yardımcıları mevcut CLI tarafından otomatik çağrılmaz; deney akışına daha sonra bağlanmalıdır. Eksik grup değerleri bütün sızıntıların dışlandığı anlamına gelmez. Gerçek ön işleme pipeline'ının yalnız eğitim verisine fit edildiğinin testi halen sonraki aşamadır.
Yeni akademik notlar paket içeriği olarak aktarıldı; makale iddiaları bu görevde bağımsız olarak doğrulanmadı. Paket belgelerindeki farklı takvim ifadeleri (4 Aralık ile 2–14 Aralık) araştırma kararı verilerek burada değiştirilmedi.
GitHub depo oluşturma, görünürlük doğrulama, Actions ve danışman daveti bu görevde çalıştırılmadı. Gerçek veri veya makale PDF'si aktarılmadı.
