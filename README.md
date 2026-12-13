# Sağlık Ağlarında Saldırı Tespiti: Sızıntıya Duyarlı Değerlendirme

BİL718 Tıp Bilişimi projesi, sağlık ağlarında (IoMT) saldırı tespitinde veri sızıntısı, yanlış pozitif oranı (FPR) ve kaynak maliyeti arasındaki ilişkiyi inceler.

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

Derin öğrenme, federatif öğrenme ve yeni bir sınıflandırıcı tasarımı ana deney kapsamı dışındadır.

## 14 Aralık 2026 — Protokol v1

Veri sızıntısı denetimi, eğitim/doğrulama ayrımı ve özellik analizleri tamamlandı. Protokol 14 Aralık 2026’da model eğitiminden önce donduruldu. Henüz model eğitilmedi ve test performansı ölçülmedi.

Doğrulama kümesinde 38.546 normal ve 1.393.627 saldırı kaydı bulunuyor. A kontrol koşulu 45 özelliği kullanır. B koşulunda IAT çıkarılır (44 özellik). İkincil duyarlılık koşulu C, IAT, Number ve Weight dışındaki 42 özelliği ve B’de seçilen hiperparametreleri kullanır. A ve B için 200 arama ve 50 nihai eğitim, C için 25 ek eğitim planlandı. Toplam bütçe **275 eğitimdir**.

**Dondurulmuş bilimsel kayıtlar**

- [Araştırma protokolü](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/protokol.md) ve [deney yapılandırması](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/deney.yaml)
- [Veri bölme sonuçları](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/bolme_20261214.json)
- [NMI analizi](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/nmi_20261214.json) ve [ayrıklaştırma duyarlılığı](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/duyarlilik_nmi.json)
- [Eğitim/test çakışma denetimi](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/duyarlilik_overlap.json) ve [42 özellikli duyarlılık denetimi](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/docs/kosul_c_42.json)
- [Model arama yapılandırması](https://github.com/tunayozkahya/iomt-leakage-aware-ids/blob/protokol-v1/configs/model_arama.yaml)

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

Ham verileri, makaleleri, oturum anahtarlarını, yerel önbellekleri ve büyük çıktıları depoya eklemeyin. Erişim ve kullanım koşullarını veri sağlayıcıları belirler.

## 4 Aralık 2026 — Veri ön denetimi

| Veri seti | Kayıt sayısı | Temel bulgu |
|---|---:|---|
| CICIoMT2024 Wi-Fi/MQTT | 8.775.013 | Metinsel eşitlikte 195 ortak vektör ve 357 etkilenen test kaydı |
| WUSTL-EHMS-2020 | 16.318 | `SrcMac` değerleri iki sınıfı tam ayırıyor. |

[Veri kartı](docs/veri_karti.md), [çakışma raporu](docs/cakisma_raporu.md), [denetim çıktısı](docs/veri_denetimi.json) ve [kaynak manifesti](docs/kaynak_manifesti.json) kaynakları ve yöntemleri belgeler. Satır eşitliği cihaz veya oturum bağımsızlığını göstermez.

## Yeniden üretilebilirlik

Python 3.11 kullanın. Depo kökünde sanal ortam yoksa önce `py -3.11 -m venv .venv` komutunu çalıştırın. Yazılım testleri ham veri gerektirmez. İlk iki komut kurulum ve test içindir.

**Veri denetimlerini ayrı bir çalışma kopyasında yürütün.** Bazı komutlar kayıtlı özetleri yeniden yazar. `CICIOMT_ROOT` ortam değişkenini `train` ve `test` klasörlerini içeren dizine ayarlayın. Denetimleri aşağıdaki sırayla çalıştırın.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/04_protokol_denetimi.py split "$env:CICIOMT_ROOT\train"
.\.venv\Scripts\python.exe scripts/04_protokol_denetimi.py audit
.\.venv\Scripts\python.exe scripts/05_duyarlilik.py nmi
.\.venv\Scripts\python.exe scripts/05_duyarlilik.py overlap "$env:CICIOMT_ROOT"
.\.venv\Scripts\python.exe scripts/06_kosul_c.py "$env:CICIOMT_ROOT"
```

### 4 Aralık ön denetimini yeniden üretme

`WUSTL_FILE` özgün WUSTL CSV dosyasını göstermelidir. Denetim kodunda ve [etiket eşlemesinde](configs/ciciomt_labels.json) kaydedilmemiş değişiklik olmamalıdır. Komut tüm kayıtları tarar ve `docs/` altındaki dört ön denetim dosyasını yeniden oluşturur. Tam tarama için birkaç GiB boş bellek ayırın.

```powershell
.\.venv\Scripts\python.exe scripts/01_veri_denetimi.py --real-data --ciciomt-root "$env:CICIOMT_ROOT" --wustl-file "$env:WUSTL_FILE" --output-dir docs
```

Linux/macOS ortam değişkenleriyle:

```bash
.venv/bin/python scripts/01_veri_denetimi.py --real-data --ciciomt-root "$CICIOMT_ROOT" --wustl-file "$WUSTL_FILE" --output-dir docs
```

### Diğer çalışma ortamları ve örnekler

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

Örnekteki ortak satır ve oturumlar denetimi sınamak için eklenmiştir.

**Gerçek CSV başlıklarını inceleme:**

```powershell
.\.venv\Scripts\python.exe scripts\00_csv_basliklari.py --data-dir data\ciciomt\train
```

Her deneyde kullanılan ayarlar ve Git sürümü kaydedilir. Bilimsel değişiklikler tarih ve gerekçeleriyle yeni bir sürümde belgelenir. `protokol-v1` etiketi ve önceki geçmiş korunur.
