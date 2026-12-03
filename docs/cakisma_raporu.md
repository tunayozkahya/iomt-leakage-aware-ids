# Çakışma ve etiket vekili denetimi — 4 Aralık 2026

Kod commit'i: `57ce271ec0c90f1e5dbb729ccfc118c704b7695e`

Bu belge scripts/01_veri_denetimi.py --real-data tarafından gerçek kaynaklardan üretilmiştir.
Kaynak konumlarını CICIOMT_ROOT ve WUSTL_FILE ortam değişkenlerinde yerel olarak tanımlayın.
Kişisel yollar depoya kaydedilmez. Komut depo kökünde çalıştırılır:

```powershell
python scripts/01_veri_denetimi.py --real-data --ciciomt-root "$env:CICIOMT_ROOT" --wustl-file "$env:WUSTL_FILE" --output-dir docs
```

Kaynaklar: [CICIoMT2024](https://www.unb.ca/cic/datasets/iomt-dataset-2024.html), [WUSTL](https://www.cs.wustl.edu/~jain/ehms/index.html). Ham verilerin yeniden dağıtımı yapılmaz; sağlayıcı koşulları geçerlidir.

Makine çıktısı: [veri_denetimi.json](veri_denetimi.json). Dosya–etiket ve SHA-256 manifesti: [kaynak_manifesti.json](kaynak_manifesti.json).

## CICIoMT2024

| Ölçüm | Sonuç |
|---|---:|
| Ortak benzersiz özellik hash'i | 195 |
| Bu hash'leri taşıyan train kayıtları | 361 |
| Bu hash'leri taşıyan test kayıtları | 357 |
| Train ek tekrar | 5119 |
| Test ek tekrar | 2065 |
| İkili normal/saldırı etiket çelişkisi | 0 |

Benzersiz vektör sayısı kayıt çokluğuyla aynı değildir. Satır silme veya yeniden bölme uygulanmadı. Bütün saldırı aileleri arasında çok sınıflı etiket çelişkisi bu ikili kontrolün kapsamı dışındadır.

## WUSTL

SrcMac benzersiz değer sayısı: **2**; sınıf başına değer sayıları: `{'0': 1, '1': 1}`. İki sınıfta ortak değer: **0**; birden fazla etiket taşıyan değer: **0**.

Bu dosyadaki ayrışma etiket vekili riski olarak incelenmelidir; genelleme veya nedensellik kanıtı değildir. Hedef dışı özellik vektörlerinde etiket çelişkisi: 0. Tek CSV için eğitim/test çakışması 0 olarak raporlanmaz.

## Yöntem ve yorum sınırları

- CICIoMT: aynı sıradaki 45 sütun zorunludur. Boş olmayan fiziksel satırın
  baş/son boşlukları kırpılır; kalan baytların 128 bit BLAKE2b özeti karşılaştırılır.
  Tırnaklı/çok satırlı CSV bu kipte kabul edilmez. Kaynak dosya bütünlüğü ayrıca
  özgün baytların SHA-256 özetiyle ölçülür; başlık ve satır sonları buna dahildir.
- WUSTL: CSV ayrıştırılır; tam satır tuple'ları ve Label/Attack Category çıkarılmış
  özellik tuple'ları ayrı karşılaştırılır. Ham MAC/IP değerleri yayımlanmaz.
- Bu işlemler metinsel kayıt eşitliğini denetler. `1` ile `1.0` sayısal olarak
  eşdeğer olsa da farklıdır. CICIoMT hash eşitliği ayrıca bayt bayt doğrulanmaz;
  teorik hash çakışması olasılığı vardır. Yöntem eski yerel CICIoMT analiziyle
  aynıdır; sentetik kipin kanonik JSON/SHA-256 yöntemiyle karıştırılmamalıdır.
- Satır eşitliği cihaz/oturum bağımsızlığı değildir. CICIoMT özellik CSV'lerinde
  güvenilir cihaz/oturum kimliği yoktur; bağımsızlık ölçülmedi. WUSTL tek CSV'dir;
  train/test bölmesi oluşturulmadı, bölmeler arası çakışma sonucu **bilinmiyor**.
- Dosya adından etiketleme, configs/ciciomt_labels.json içindeki açık eşlemeye
  dayanır. Manifest dışı/eksik dosya hata verir; bilinmeyen dosya saldırı sayılmaz.
- Eksik/NaN/Inf taraması veri kalitesi göstergesidir; fiziksel ölçüm geçerliliğini
  kanıtlamaz. Kaynak SHA-256 yerel sürümü tanımlar, yayıncı imzası değildir.
- Hiçbir model eğitilmedi, kilitli test performansı ölçülmedi, doğrulama bölmesi
  oluşturulmadı. Bunlar AS1–AS3 cevapları değil gerçek veri ön denetim sonuçlarıdır.
- Sentetik testler yazılım davranışını sınar; bu gerçek veri sayılarının yerine geçmez.
