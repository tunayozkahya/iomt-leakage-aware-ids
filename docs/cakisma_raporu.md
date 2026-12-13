# Çakışma ve etiket vekili denetimi — 4 Aralık 2026

Kod commit'i: `5c63dbbb545a6b0acf3acf2998cbc5e62a062aca`

`scripts/01_veri_denetimi.py` ile [CICIoMT2024](https://www.unb.ca/cic/datasets/iomt-dataset-2024.html) ve [WUSTL-EHMS-2020](https://www.cs.wustl.edu/~jain/ehms/index.html) verileri denetlendi. [Denetim çıktısı](veri_denetimi.json) ve [kaynak manifesti](kaynak_manifesti.json) sonuçları ve dosya özetlerini içerir.

## CICIoMT2024

| Ölçüm | Sonuç |
|---|---:|
| Ortak benzersiz özellik özeti | 195 |
| Etkilenen eğitim kaydı | 361 |
| Etkilenen test kaydı | 357 |
| Eğitim kümesindeki ek tekrar | 5.119 |
| Test kümesindeki ek tekrar | 2.065 |
| İkili etiket çelişkisi | 0 |

Bir özellik özeti birden çok kayda karşılık gelebilir. Kayıt silinmedi ve sağlayıcı bölmesi korundu. Etiket çelişkisi yalnızca normal ve saldırı sınıfları arasında incelendi.

## WUSTL-EHMS-2020

İki `SrcMac` değerinin her biri yalnızca bir sınıfta görüldü. Bu ayrışma etiket vekili riski taşır. `Label` ve `Attack Category` çıkarılarak karşılaştırılan özellik vektörlerinde ikili etiket çelişkisi bulunmadı. Tek CSV henüz eğitim ve teste ayrılmadığından bölmeler arası çakışma bilinmiyor.

## Yöntem ve sınırlılıklar

CICIoMT2024’te aynı sıradaki 45 alanı içeren satırların baş ve son boşlukları kırpıldı. BLAKE2b-128 özetlerinin eşleşmesi ayrıca bayt düzeyinde doğrulanmadı. Özgün dosyaların bütünlüğü SHA-256 ile kaydedildi.

Metinsel karşılaştırmada `1` ve `1.0` farklıdır. Satır karşılaştırması cihaz veya oturum bağımsızlığını kanıtlamaz. CICIoMT2024 özellik dosyalarında bu amaçla kullanılabilecek güvenilir kimlikler yoktur.

4 Aralık itibarıyla doğrulama ayrımı, model eğitimi ve test performansı ölçümü yapılmamıştı. Sonraki sayısal çakışma, doğrulama ve özellik sızıntısı incelemeleri [14 Aralık tarihli dondurulmuş protokolde](https://github.com/tunayozkahya/iomt-leakage-aware-ids/tree/protokol-v1) yer alır.
