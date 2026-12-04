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

## Mevcut Word güncelleme betiği

`scripts/belge_guncelle_04_aralik.py`, daha önce kullanılan 4 Aralık güncelleme betiğinin sürümlenen kopyasıdır. Kapak tarihini, AS2 açıklamasını, veri/GitHub bilgilerini, AS1–AS3 ve takvim tablolarını, kullanım beyanını ve Ek A notlarını mevcut Word üzerinde günceller. Akademik veya karma üslup alternatiflerini üreten betikler bu depoya alınmamıştır.

Girdi bağımlılığı `BIL718_27_Kasim_Kapakli_Tek_Font_Dogal_Akademik.docx` dosyasının özgün paragraf metinleri ve tablo sırasıdır; herhangi bir DOCX üzerinde genel amaçlı çalışmaz. Python ve `python-docx` gerekir; belge işleme bağımlılığı mevcut veri denetimi `requirements.txt` dosyasına dahil değildir ve kullanılan kesin paket sürümü kayıtlı değildir. `--input` ve `--output` yolları açıkça verilmelidir. Kişisel Downloads yolu yerine depodaki kopyada yalnız göreli varsayılan girdi adı kullanılır; özgün yerel betik korunmuştur.

Betik mevcut veri sonuçlarını yeniden hesaplamaz; içindeki tarihli metin ve sayıları belgeye aktarır. Varsayılan çıktısı `BIL718_04_Aralik_Teslim_Belgesi.docx` olup seçilen nihai `BIL718_04_Aralik_Teslim_Belgesi_Duzenlenmis.docx` ile aynı dosya değildir. `belge_son_duzeltmeler.py`, 4 Aralık kontrolünde Downloads ve BIL718_GUNCEL altında bulunamadı. Son düzenlemelerin üretim zinciri ve nihai dosyanın birebir yeniden üretimi **doğrulanmamıştır**. Bu ekleme sırasında betik çalıştırılmamış, Word içeriği veya meta verileri değiştirilmemiştir. Kaynak Word dosyaları Git dışında kalır.

## Yeniden üretilebilirlik ilkeleri

- Her deneyde kullanılan `configs/deney.yaml` ve ilgili Git commit kaydedilir.
- Ön işleme yalnız eğitim verisi üzerinden öğrenilir; test verisiyle eşik, özellik veya model seçilmez.
- Model eğitimi ve kilitli testten önce protokol ve ayarlar gözden geçirilerek sürüm etiketiyle dondurulur.
- Etiket vekili kimlik alanları ana deneyde kontrol edilir; sızıntıya elverişli özellikleri içeren koşul ayrı raporlanır.
- Eksik veya henüz bağımsız doğrulanmamış bulgular kesin sonuç olarak sunulmaz.
