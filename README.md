# Sağlık Ağlarında Saldırı Tespiti: Sızıntıya Duyarlı Değerlendirme

BİL718 Tıp Bilişimi araştırma projesi. Bu depo, sağlık ağlarında (IoMT) saldırı tespitinde **veri sızıntısı**, **düşük yanlış pozitif oranı (FPR)** ve **kaynak maliyeti** arasındaki ilişkileri karşılaştırmak için geliştirilen araştırma protokolünü, veri denetim kodlarını ve yeniden üretilebilirlik kayıtlarını içerir.

**Çalışmanın durumu:** Resmî kaynaklardan edinilen verilerin dosya bütünlüğü ve ön denetim bulguları belgelenmiştir. Henüz model eğitimi, kilitli test değerlendirmesi veya nihai deneysel performans sonucu yayımlanmamıştır.

## Araştırma kapsamı

| Boyut | Tasarım |
|---|---|
| Birincil veri seti | CICIoMT2024, Wi-Fi/MQTT özellik CSV dosyaları; sağlayıcının train/test ayrımı korunur ve denetlenir |
| İkincil veri seti | WUSTL-EHMS-2020; ayrı analiz, veri setleri birleştirilmez |
| Modeller | Lojistik regresyon (LR), Random Forest (RF), XGBoost, LightGBM, CatBoost |
| AS1 | Sızıntı riski taşıyan özellikler denetlendiğinde model başarısı ve sıralaması değişiyor mu? |
| AS2 | %1 ve %5 FPR hedeflerinde saldırı duyarlılığı ve model sıralaması nasıl değişiyor? |
| AS3 | Benzer tespit başarısı sağlayan modeller arasında kaynak maliyeti daha düşük olan seçilebilir mi? |
| Değerlendirme | Eşikler ve hiperparametreler yalnız eğitim/doğrulamada seçilir; kilitli test ayar için kullanılmaz |

Derin öğrenme, federatif öğrenme ve yeni bir sınıflandırıcı tasarımı ana deney kapsamına alınmaz. Araştırma sorularının ölçütleri, aday pratik önem marjları ve test öncesi kararlar için [deney protokolüne](docs/protokol.md) bakın.

## Veri kaynakları ve depolama

**CICIoMT2024** resmî bilgi: <https://www.unb.ca/cic/datasets/iomt-dataset-2024.html>; kayıt/indirme: <https://cicresearch.ca/IOTDataset/CICIoMT2024/>. Yalnız `WiFI_and_MQTT/attacks/CSV/train` (51 dosya) ve `test` (21 dosya) kapsam dahilindedir. Profiling, Bluetooth ve ham PCAP dosyaları bu analiz kapsamına alınmaz.

**WUSTL-EHMS-2020** resmî kaynak: <https://www.cs.wustl.edu/~jain/ehms/index.html>; veri dosyası `wustl-ehms-2020_with_attacks_categories.csv`.

Dosyaları şu yapıyla yerel olarak yerleştirin:

```text
data/
├── ciciomt/
│   ├── train/       # 51 özgün eğitim CSV dosyası
│   └── test/        # 21 özgün test CSV dosyası
└── wustl/           # özgün WUSTL CSV
```

**Ham CSV/PCAP, PDF, oturum anahtarları ve büyük sonuç dosyaları GitHub'a yüklenmez.** Veri kaynakları, dosya sayıları, toplam boyutlar ve WUSTL SHA-256 kaydı [veri kartında](docs/veri_karti.md); kaynak rapor ve analiz kodu sürümlerinin SHA-256 kayıtları [çakışma raporunda](docs/cakisma_raporu.md) bulunur. Dosya bazlı 72 CSV envanteri yerel kaynak kayıtlardadır; bu depoda ayrı bir TSV manifesti yoktur. Kullanım ve erişim koşulları veri sağlayıcısına aittir.

## Veri ön denetimi — özet

| Veri seti | Kayıt sayısı | Temel bulgu |
|---|---:|---|
| CICIoMT2024 Wi-Fi/MQTT | 8.775.013 | 51 eğitim, 21 test CSV; 195 benzersiz ortak özellik satırı (357 test kaydı) |
| WUSTL-EHMS-2020 | 16.318 | `SrcMac` değerlerinin normal/saldırı etiketiyle birebir örtüşmesi; yüksek sızıntı riski |

Bunlar **yerel dosya inceleme kayıtlarından aktarılan ön bulgulardır**, bağımsız model testi değildir. Bu depo sürümünde ham veriler bulunmadığından tüm kayıtlar burada yeniden analiz edilmemiştir. CICIoMT2024'ün özellik CSV'lerinde cihaz/oturum kimliği bulunmadığı için oturum bağımsızlığı henüz doğrulanamaz. Ayrıntılar: [veri kartı](docs/veri_karti.md), [çakışma raporu](docs/cakisma_raporu.md).

## Kurulum ve yazılım testleri

Python 3.11 gereklidir. Aşağıdaki Windows PowerShell komutları depo kökünden çalıştırılır:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

`py -3.11` kurulum bulamazsa `python --version` ile Python 3.11 sürümünü doğrulayıp `python -m venv .venv` kullanın. Var olan `.venv` ortamını yeniden oluşturmak gerekmez.

Linux/macOS:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
```

**Sentetik örnek denetimi:**

```powershell
.\.venv\Scripts\python.exe scripts\01_veri_denetimi.py --train-dir examples\demo_train --test-dir examples\demo_test --label-column label --normal-label Benign --group-columns session_id --output-dir results\demo
```

Örnek dosyalar bilerek ortak satır/oturum içerir; bunlar gerçek veri seti sonuçları değildir. `pytest` testleri yazılımın denetim kontrollerini sınar, model başarısını ölçmez.

**Gerçek CSV başlıklarını inceleme:**

```powershell
.\.venv\Scripts\python.exe scripts\00_csv_basliklari.py --data-dir data\ciciomt\train
```

CICIoMT2024 dosyalarında etiket sütunu bulunmaz; yerel ön denetimde etiketler dosya adından türetilmiştir. Mevcut `01_veri_denetimi.py` bir etiket sütunu gerektirir ve `--labels-from-filenames` seçeneğini desteklemez. Orijinal CSV'ler değiştirilmeden ayrı bir dosya–etiket manifesti/uyarlama katmanı hazırlanmalıdır. Bu depoda `04_dosya_butunlugu.py` bulunmaz.

Etiket sütunu bulunan veri için `--label-column` ve doğrulanmış `--normal-label` değerleri kullanılır. `--max-rows` ile yapılan inceleme kısmi denetimdir. Depodaki denetim betiği etiket dışındaki ham metin özelliklerini kanonik sütun sırası ve SHA-256 ile karşılaştırır; sayısal eşdeğerlik veya cihaz bağımsızlığı sağlamaz. Yerel kaynak analizinin farklı yöntemi ve yeniden üretim sınırları [çakışma raporunda](docs/cakisma_raporu.md) açıklanmıştır.

## Proje dizini

```text
iomt-leakage-aware-ids/
├── README.md
├── github.txt
├── requirements.txt
├── requirements-models.txt
├── .gitignore
├── configs/deney.yaml
├── docs/
│   ├── protokol.md
│   ├── veri_karti.md
│   └── cakisma_raporu.md
├── data/                    # yerel ham veri; Git dışında
├── results/                 # yerel sonuçlar; Git dışında
├── examples/                # sentetik demo verileri
├── scripts/                 # çalıştırılabilir analiz betikleri
├── src/                     # denetim yardımcıları
├── tests/                   # otomatik testler
└── .github/workflows/ci.yml
```

## Yeniden üretilebilirlik ilkeleri

- Her deneyde kullanılan `configs/deney.yaml` ve ilgili Git commit kaydedilir.
- Ön işleme yalnız eğitim verisi üzerinden öğrenilir; test verisiyle eşik, özellik veya model seçilmez.
- Model eğitimi ve kilitli testten önce protokol ve ayarlar gözden geçirilerek sürüm etiketiyle dondurulur.
- Etiket vekili kimlik alanları ana deneyde kontrol edilir; sızıntıya elverişli özellikleri içeren koşul ayrı raporlanır.
- Eksik veya henüz bağımsız doğrulanmamış bulgular kesin sonuç olarak sunulmaz.
