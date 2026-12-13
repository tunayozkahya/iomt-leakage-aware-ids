# Sağlık Ağlarında Saldırı Tespiti: Sızıntıya Duyarlı Değerlendirme

BİL718 Tıp Bilişimi araştırma projesi. Bu depo, sağlık ağlarında (IoMT) saldırı tespitinde **veri sızıntısı**, **düşük yanlış pozitif oranı (FPR)** ve **kaynak maliyeti** arasındaki ilişkileri karşılaştırmak için geliştirilen araştırma protokolünü, veri denetim kodlarını ve yeniden üretilebilirlik kayıtlarını içerir.

**Protokol v1**, 14 Aralık 2026 tarihinde model eğitiminden ve ilk model performansı ölçümünden önce donduruldu. Veri denetimleri tamamlandı. Model eğitimi ve kilitli test değerlendirmesi yapılmadı.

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

**Ham CSV/PCAP, PDF, oturum anahtarları ve büyük sonuç dosyaları GitHub'a yüklenmez.** Veri kaynakları, dosya sayıları, toplam boyutlar ve WUSTL SHA-256 kaydı [veri kartında](docs/veri_karti.md); analiz kodunun commit ve SHA-256 kayıtları [makine çıktısında](docs/veri_denetimi.json), çakışma sonuçları [çakışma raporunda](docs/cakisma_raporu.md) bulunur. Dosya bazlı 72 CSV envanteri ve WUSTL özeti `docs/kaynak_manifesti.json` içindedir; dosya–etiket sözleşmesi `configs/ciciomt_labels.json` ile sürümlenir. Kullanım ve erişim koşulları veri sağlayıcısına aittir.

## Veri ön denetimi — özet

| Veri seti | Kayıt sayısı | Temel bulgu |
|---|---:|---|
| CICIoMT2024 Wi-Fi/MQTT | 8.775.013 | 51 eğitim, 21 test CSV; 195 benzersiz ortak özellik satırı (357 test kaydı) |
| WUSTL-EHMS-2020 | 16.318 | `SrcMac` değerlerinin normal/saldırı etiketiyle birebir örtüşmesi; yüksek sızıntı riski |

Bunlar **gerçek CSV denetimi bulgularıdır**, model performansı değildir. `scripts/01_veri_denetimi.py --real-data` kaynak dosyaları değiştirmeden bu sayıları üretir. Makine çıktısı `docs/veri_denetimi.json`, kod commit'i ve komutlar veri kartındadır. Cihaz/oturum bağımsızlığı CSV satır eşitliğinden çıkarılamaz.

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

### Gerçek iki veri setini tek komutla denetleme

Mevcut kaynakları yeniden indirmeden kullanın. `CICIOMT_ROOT` ortam değişkeni, `train/` ve `test/` içeren CICIoMT kaynak dizinini; `WUSTL_FILE` özgün tek CSV dosyasını göstermelidir. Kişisel mutlak yolları belge veya commit içine yazmayın. Ham dosyalar Git dışındaki mevcut konumlarında kalabilir.

```powershell
.\.venv\Scripts\python.exe scripts/01_veri_denetimi.py --real-data --ciciomt-root "$env:CICIOMT_ROOT" --wustl-file "$env:WUSTL_FILE" --output-dir docs
```

Linux/macOS ortam değişkenleriyle:

```bash
.venv/bin/python scripts/01_veri_denetimi.py --real-data --ciciomt-root "$CICIOMT_ROOT" --wustl-file "$WUSTL_FILE" --output-dir docs
```

Önce denetim kodunu ve etiket manifestini commit edin: gerçek veri kipi bu dosyalarda bekleyen değişiklik varsa durur. Sonra yukarıdaki komutu çalıştırın. Üretilen `docs/veri_karti.md`, `docs/cakisma_raporu.md`, `docs/veri_denetimi.json` ve `docs/kaynak_manifesti.json` ayrı çıktı commit'ine girer. Kod commit'i ve kod dosyalarının SHA-256 değerleri çıktıda otomatik kaydedilir. Aynı kod/kaynaklarla çıktı deterministiktir.

CICIoMT2024 etiketsiz 45 özellik CSV'si için `configs/ciciomt_labels.json` dosya–aile–ikili etiket eşlemesini kullanır: Benign=0, listelenmiş saldırılar=1. Eksik veya manifest dışı CSV sessizce atlanmaz. Sağlayıcı bölmesi korunur. WUSTL tek CSV olarak denetlenir; `Label` ve `Attack Category` özellik tekrarından dışlanır. `SrcMac` ile sınıf ilişkisi yalnız toplulaştırılmış değer sayılarıyla açıklanır; ham adresler veya kişisel kaynak yolları çıktılara yazılmaz.

Gerçek kip tüm kayıtları tarar, örnekleme yapmaz ve benzersiz ortak vektörlerle bu vektörlerin her bölmedeki kayıt çokluklarını ayrı verir. CICIoMT'te kırpılmış satır baytlarının BLAKE2b hash eşitliği, WUSTL'de ayrıştırılmış metin tuple eşitliği kullanılır. `1` ve `1.0` birleştirilmez. Satır eşitliği sayısal eşdeğerlik veya cihaz/oturum bağımsızlığı anlamına gelmez. CICIoMT yöntemi önceki yerel `organize_and_verify_72.py`, WUSTL yöntemi `analyze_wustl.py` analizlerinden uyarlanmıştır; eski betiklerin taşıma/silme adımları alınmamıştır. Counter tabanlı tam tarama için yeterli RAM gerekir; bu veri hacminde birkaç GiB boş bellek ayırın.

Eski sentetik kip ve `--max-rows` desteği korunur. Sentetik çıktılar `results/demo` altında kalır; gerçek veri kartının yerine kullanılmaz.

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
- Bilimsel değişiklikler tarih ve gerekçeleriyle yeni bir sürümde kaydedilir. `protokol-v1` etiketi ve önceki Git geçmişi korunur.
- Etiket vekili kimlik alanları ana deneyde kontrol edilir; sızıntıya elverişli özellikleri içeren koşul ayrı raporlanır.
- Eksik veya henüz bağımsız doğrulanmamış bulgular kesin sonuç olarak sunulmaz.

## 14 Aralık 2026 — Protokol v1

[Nihai protokol](docs/protokol.md) ile [deney ayarları](configs/deney.yaml) birlikte uygulanır. [Bölme](docs/bolme_20261214.json) yalnız sağlayıcı eğitiminden oluşturuldu. Doğrulamada 38.546 normal ve 1.393.627 saldırı kaydı var. [İlk NMI](docs/nmi_20261214.json) ve [ek NMI](docs/duyarlilik_nmi.json) yalnız iç eğitime dayanır. [44 alanlı denetimde](docs/duyarlilik_overlap.json) 1.801 ortak vektör, 658.515 eğitim ve 217.876 test eşleşmesi bulundu. İki koşulun ortak duyarlılık alt kümesi 1.396.306 satırdır. Bu sayılar test performansı ölçmez. [Model arama planı](configs/model_arama.yaml) çalıştırılmadı.

Python 3.11 ve requirements.txt ile testler ham veri gerektirmez. Aşağıdaki PowerShell komutlarında CICIOMT_ROOT, train ve test alt klasörlerini içeren yerel dizindir. Büyük veride adımları sıralı çalıştırın. Mevcut sonuçları korumak için yeniden üretim komutlarını ayrı bir çalışma kopyasında çalıştırın. 04 betiği mevcut bilimsel özetleri korur ve yeniden üretim özetlerini results/dec14 altında tutar. Yerel önbelleği yeniden oluşturur. İlk 04 çalışması Python 3.11.5, NumPy 1.26.4, PyYAML 6.0 ve psutil 5.9.0 kullandı. 05 denetiminde NumPy 2.1.3 kullanıldı. Süre ve bellek makineye göre değişir.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/04_protokol_denetimi.py split "$env:CICIOMT_ROOT\train"
.\.venv\Scripts\python.exe scripts/04_protokol_denetimi.py audit
.\.venv\Scripts\python.exe scripts/05_duyarlilik.py nmi
.\.venv\Scripts\python.exe scripts/05_duyarlilik.py overlap "$env:CICIOMT_ROOT"
.\.venv\Scripts\python.exe scripts/06_kosul_c.py "$env:CICIOMT_ROOT"
```

[Protokol v1](docs/protokol.md) A kontrol (45), B IAT denetimli (44) ve C ikincil duyarlılık (42, IAT/Number/Weight hariç) içerir. C, B parametrelerini devralır. A/B araması 200, nihai A/B 50, C 25 olmak üzere plan 275 eğitimdir. Gerçek eğitim yapılmadı. Politika v2 yalnız C ekini getirir. V1 manifesti korunur. [42 alanlı denetimde](docs/kosul_c_42.json) iç eğitim ve doğrulama arasında ortak vektör yoktur. C içeren çiftler için test_keep42.npy bağımsız hesaplanmış ve test_keep44.npy ile aynı üyeliği vermiştir.

05 nmi doğrulanmış iç eğitim önbelleğini gerektirir. 05 overlap orijinal CSV dosyalarını salt okunur kullanır. results/dec14/test_keep44.npy içinde True satırları iki koşulda da korunur. Ham veriyi, yerel yolları ve önbelleği paylaşmayın.
