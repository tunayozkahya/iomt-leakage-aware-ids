# IoMT Leakage-Aware IDS | BİL718 Tıp Bilişimi

Sağlık ağlarında saldırı tespitinin, **veri sızıntısı denetimi**, **düşük yanlış alarm** ve **kaynak tüketimi** açısından kontrollü değerlendirilmesi. Bu depo, araştırma protokolünün ve deneylerin yeniden üretilebilir olması için hazırlanmıştır. **Gerçek veri hazırlama raporlarının kapsamı belirtilmiş özetlerini içerir; model eğitimi veya model başarım sonucu içermez.**

## Değişmeyen araştırma kapsamı

| Boyut | Karar |
|---|---|
| Birincil veri | CICIoMT2024; Wi-Fi/MQTT özellik CSV'leri; sağlayıcının train/test ayrımında ilk kayıt denetimi raporlandı |
| İkincil veri | WUSTL-EHMS-2020; **ayrı** analiz, CICIoMT ile birleştirme/dış doğrulama yok |
| Modeller | Logistic Regression (LR), Random Forest (RF), XGBoost, LightGBM, CatBoost |
| AS1 | Kimlik/oturum/etiket vekili sızıntısı denetlendiğinde başarı ve sıralama değişiyor mu? |
| AS2 | %1 ve %5 FPR hedeflerinde saldırı duyarlılığı ve model sıralaması nasıl değişiyor? |
| AS3 | Benzer başarıda CPU gecikmesi, RAM, eğitim süresi ve model boyutu açısından tercih değişiyor mu? |
| Test ilkesi | Eşik/hyperparametre yalnız eğitim ve doğrulama içinden seçilir; bağımsız test ayar seçiminde kullanılmaz |

**Derin öğrenme, federatif öğrenme veya yeni bir saldırı tespit modeli geliştirme ana deneyin parçası değildir.** Bu konular yalnız literatür bağlamında ele alınır.

## 27 Kasım aşamasında çalışan komutlar

**Gereksinim:** Windows 11 veya Linux/macOS, Python 3.11. `scripts/01_veri_denetimi.py` yalnız Python standart kütüphanesine ihtiyaç duyar. Test için `pytest` gerekir.

PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

`py -3.11` kurulum bulamazsa önce `python --version` ile 3.11 sürümünü doğrulayın ve `python -m venv .venv` kullanın. Mevcut ortam Python 3.11.5 ile doğrulanmıştır; var olan `.venv` ortamını yeniden oluşturmak gerekmez. Test paketi 20 test içerir.

Linux/macOS:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
```

Önce **tamamen sentetik** örnek veride çalıştırın:

```powershell
.\.venv\Scripts\python.exe scripts\00_csv_basliklari.py --data-dir examples\demo_train
.\.venv\Scripts\python.exe scripts\01_veri_denetimi.py --train-dir examples\demo_train --test-dir examples\demo_test --label-column label --normal-label Benign --group-columns session_id --output-dir results\demo
```

Çıktılar: `results/demo/audit.json` ve `results/demo/veri_karti.md`. Örnek veri bilerek **1 ortak satır ve 2 ortak oturum** içerir; amaç, denetimin bunları yakaladığını görmektir. **Bu sonuçlar CICIoMT2024 veya WUSTL-EHMS-2020 bulgusu değildir.**

## Gerçek veri nereden alınır?

1. **CICIoMT2024 (resmî kaynak):** <https://www.unb.ca/cic/datasets/iomt-dataset-2024.html>. WiFi_and_MQTT bölümünün CSV özellik verilerini, kaynağın tanımladığı **train** ve **test** dosya yapısını bozmadan indirin. Ana analizde Bluetooth verisini karıştırmayın.
2. **WUSTL-EHMS-2020 (resmî kaynak):** <https://www.cs.wustl.edu/~jain/ehms/index.html>. Bu veri, ana veri setiyle birleştirilmeden ayrı raporlanacak.

Verileri sırasıyla `data/ciciomt/train/`, `data/ciciomt/test/` ve `data/wustl/` içine koyun. `data/` ve `results/` **Git'e dahil edilmez**. Resmî sitelerdeki erişim koşullarına ve veri lisansına uyun.

27 Kasım gerçek veri özeti [veri kartında](docs/veri_karti.md), yöntem ve sınırlar [çakışma raporunda](docs/cakisma_raporu.md) bulunur. Ham veriler ayrı yerel veri hazırlama alanındadır; bu depoya kopyalanmaz. Aşağıdaki yollar yalnız yerel kullanım örnekleridir.

İlk adım **gerçek CSV sütunlarını görmek**:

```powershell
.\.venv\Scripts\python.exe scripts\00_csv_basliklari.py --data-dir data\ciciomt\train
```

**Mevcut CICIoMT2024 72 CSV dosyasında etiket sütunu yoktur; aşağıdaki komut bu dosyalara doğrudan uygulanamaz.** Dosya adı–etiket manifesti için ayrı uyarlama gerekir; orijinal CSV değiştirilmez.

Etiket sütunu bulunan veriler için **gerçek** etiket sütunu ve normal sınıf adını kullanarak çalıştırın (aşağıdakiler sadece şablon):

```powershell
.\.venv\Scripts\python.exe scripts\01_veri_denetimi.py --train-dir data\ciciomt\train --test-dir data\ciciomt\test --label-column GERCEK_ETIKET_SUTUNU --normal-label GERCEK_NORMAL_ETIKET --output-dir results\ciciomt_audit
```

Oturum veya cihaz kimliğinin **hangi sütun olduğundan emin olduğunuzda** örneğin `--group-columns OturumSutunu` ekleyin. Bu alanı tahmin etmeyin. Sütun adları gerçekten farklıysa betik güvenli biçimde hata verir; veri şeması eşitlenmeden karşılaştırma yapılmaz.

### Veri denetimi neleri raporlar?

- Her kaynak CSV'nin **SHA-256** değeri ve okunan satır sayısı.
- Eğitim/test sınıf dağılımı; normal etiket açıkça verilmişse normal örnek sayısı.
- Bölme içi yinelenen özellik satırları ve bölmeler arası birebir ortak özellik satırları.
- Aynı özelliklere farklı etiket verilmişse çelişkili kayıt sayısı.
- Belirtilmişse eğitim/test arasında ortak cihaz/oturum kimlikleri.
- Yalnız sütun adlarına göre **inceleme gerektiren** MAC/IP, cihaz, zaman ve oturum alanları.

**Sınırlılık:** Kayıt hash'i, *etiket dışındaki bütün mevcut özelliklerin ham metin değerlerini* kullanır. Farklı akış kimliğiyle kaydedilmiş aynı trafiği tespit etmeyebilir; bu yüzden grup/kimlik ve dolaylı sızıntı analizi ayrıca yapılmalıdır. Sütun adının şüpheli görünmesi tek başına sızıntı kanıtı değildir. `--max-rows 1000` gibi kısmi denetimler tam sonuç diye raporlanmaz. Hash'ler satır içeriklerini dışa çıkarmadan karşılaştırma yapar; SHA dosya bütünlüğü için tutulur.

## Proje yapısı

```text
iomt-leakage-aware-ids/
├── README.md                    # araştırma, kaynaklar, komutlar
├── KURULUM_WINDOWS.txt          # Windows 11 hızlı kurulum
├── requirements.txt             # sabit test bağımlılıkları
├── requirements-models.txt      # sonraki aşama, 5 ML modeli için aday sürümler
├── .gitignore                   # veri ve büyük çıktılar Git dışı
├── github.txt                   # doğrulanmış private GitHub bağlantısı
├── configs/deney.yaml           # taslak: modeller/eşikler/tohumlar
├── docs/protokol.md             # AS1–AS3, ölçümler, istatistik ve dondurma kapısı
├── docs/veri_karti.md           # kapsamı belirtilmiş gerçek veri özeti
├── docs/27_kasim_teslim_kontrol.md
├── data/                         # indirilmiş veri; Git'e girmez
├── results/                      # rapor/ham analiz; Git'e girmez
├── examples/demo_train/         # yalnız sentetik CSV
├── examples/demo_test/          # yalnız sentetik CSV
├── scripts/00_csv_basliklari.py  # ilk sütun keşfi
├── scripts/01_veri_denetimi.py   # veri kartı ve tekrar/çakışma denetimi
├── src/audit_utils.py           # kanonik şema, hashing, dosya yardımcıları
├── tests/                       # otomatik testler
└── .github/workflows/ci.yml     # GitHub'da sürekli test
```

## GitHub teslim durumu

Depo: [tunayozkahya/iomt-leakage-aware-ids](https://github.com/tunayozkahya/iomt-leakage-aware-ids), **PRIVATE**. Bağlantı `github.txt` içindedir. Mevcut depoda yeniden `git init` veya depo oluşturma işlemi yapılmaz. Sonraki değişikliklerde dosyalar tek tek incelenip açık dosya listesiyle eklenir.

27 Kasım kontrolde bekleyen collaborator daveti yoktur ve erişim listesinde yalnız depo sahibi vardır. Danışmanın kullanıcı adı ve açık davet onayı beklenir. `protokol-v1` etiketi oluşturulmamıştır; gerçek veri denetiminin kalan sınırları ve deney kararları kesinleşmeden oluşturulmayacaktır.

## Sonraki aşama

2–14 Aralık: gerçek veri kartı, çakışma analizleri, doğrulama ayrımı, özellik sızıntısı ve eğitimden öğrenilen ön işleme pipeline'ının testi; ardından protokolün dondurulması. 15–28 Aralık: beş modelin eğitimi ve düşük FPR deneyleri. 15 Ocak: kaynak verimliliği ve tam rapor. Testten sonra sonuçlara bakarak eşik/hyperparametre değiştirilmez.

## 27 Kasım revizyonu: gerçek veri / PDF işlemleri

**Yeni eklenen dosyalar:**

- `src/split_guards.py`: eğitim, doğrulama ve test için eş satır/grup çakışması kontrolü ve ana koşulun şüpheli sütunlar konusunda koruması. **Bölme yapmaz veya model eğitmez.**
- `tests/test_split_guards.py`: üç bölme kontrolü ve şüpheli sütunlar için testler.
- `scripts/02_wustl_resmi_indir.py`: WUSTL-EHMS-2020 CSV'yi sabit resmî üniversite kaynak URL'sinden `data/wustl/` içine indirir; mevcut dosyayı ezmez, SHA-256 ve dosya boyutunu kaydeder. Bunu *internet erişimi olan kendi bilgisayarında* çalıştır:

  ```powershell
  .\.venv\Scripts\python.exe scripts\02_wustl_resmi_indir.py
  ```

  İndirme gerçekleştiğinde `data/wustl/indirme_kaydi.json` oluşturulur; veri kendiliğinden incelenmiş veya WUSTL için train/test ayrımı oluşturulmuş **olmaz**.
- `scripts/03_pdf_adlandir.py`: gerçekten mevcut 19 PDF için kullanıcının **doğruladığı** isim eşlemelerini dosya adı olarak uygular. İlk olarak yedek al; ardından manifestte `old_name,new_name` sütunlarını doldur. Ön izleme:

  ```powershell
  .\.venv\Scripts\python.exe scripts\03_pdf_adlandir.py --pdf-dir "C:\PDF_KLASORU" --manifest "C:\pdf_esleme.csv"
  ```

  Ön izleme doğruysa *bilinçli olarak* `--apply` ekle. Dosyaları görmeden adları tahmin etme.

**CICIoMT2024:** `https://www.unb.ca/cic/datasets/iomt-dataset-2024.html` resmi indirme formundan edinilmelidir. WiFi_and_MQTT/attacks/csv altındaki train/test dosyaları korunmalıdır. Resmî dosyalar sınıfa göre ayrılmış fakat CSV'de etiket sütunu yoksa, mevcut `01_veri_denetimi.py` betiğine sahte `label` sütunu ekleyerek orijinal dosyaları değiştirme; önce dosya isimleri ile etiketleri doğrula ve etiketlemeyi proje içinde ayrı bir dönüştürme/manifest katmanı olarak tasarla. Bu yetenek henüz mevcut betiğe uygulanmadı.

**Gerçek veri raporu ve GitHub durumları:** Private depo ve gerçek veri rapor özetleri mevcuttur. Ham veriler, PDF'ler, çerezler ve yerel sonuçlar Git dışında tutulur. [Güncel kapanış durumu](docs/27_kasim_son_durum.md), önceki ZIP hazırlık raporlarının tarihsel durum ifadelerinin yerini alır.
