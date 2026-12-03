# Gerçek veri kartı — 4 Aralık 2026

Kod commit'i: `57ce271ec0c90f1e5dbb729ccfc118c704b7695e`

Bu belge scripts/01_veri_denetimi.py --real-data tarafından gerçek kaynaklardan üretilmiştir.
Kaynak konumlarını CICIOMT_ROOT ve WUSTL_FILE ortam değişkenlerinde yerel olarak tanımlayın.
Kişisel yollar depoya kaydedilmez. Komut depo kökünde çalıştırılır:

```powershell
python scripts/01_veri_denetimi.py --real-data --ciciomt-root "$env:CICIOMT_ROOT" --wustl-file "$env:WUSTL_FILE" --output-dir docs
```

Kaynaklar: [CICIoMT2024](https://www.unb.ca/cic/datasets/iomt-dataset-2024.html), [WUSTL](https://www.cs.wustl.edu/~jain/ehms/index.html). Ham verilerin yeniden dağıtımı yapılmaz; sağlayıcı koşulları geçerlidir.

Makine çıktısı: [veri_denetimi.json](veri_denetimi.json). Dosya–etiket ve SHA-256 manifesti: [kaynak_manifesti.json](kaynak_manifesti.json).

## CICIoMT2024 Wi-Fi/MQTT

| Bölme | Dosya | Kayıt | Normal (0) | Saldırı (1) | Ek tekrar |
|---|---:|---:|---:|---:|---:|
| train | 51 | 7160831 | 192732 | 6968099 | 5119 |
| test | 21 | 1614182 | 37607 | 1576575 | 2065 |

Toplam **8775013** kayıt; **230339** normal (%2.6249); 2277424418 bayt. Eksik/NaN/Inf içeren bildirilen satır: 0.

### Saldırı ailesi dağılımları

| Aile | Train | Test |
|---|---:|---:|
| ARP_Spoofing | 16047 | 1744 |
| Benign | 192732 | 37607 |
| MQTT-DDoS-Connect_Flood | 173036 | 41916 |
| MQTT-DDoS-Publish_Flood | 27623 | 8416 |
| MQTT-DoS-Connect_Flood | 12773 | 3131 |
| MQTT-DoS-Publish_Flood | 44376 | 8505 |
| MQTT-Malformed_Data | 5130 | 1747 |
| Recon-OS_Scan | 16832 | 3834 |
| Recon-Ping_Sweep | 740 | 186 |
| Recon-Port_Scan | 83981 | 22622 |
| Recon-VulScan | 2173 | 1034 |
| TCP_IP-DDoS-ICMP | 1537476 | 349699 |
| TCP_IP-DDoS-SYN | 801962 | 172397 |
| TCP_IP-DDoS-TCP | 804465 | 182598 |
| TCP_IP-DDoS-UDP | 1635956 | 362070 |
| TCP_IP-DoS-ICMP | 416292 | 98432 |
| TCP_IP-DoS-SYN | 441903 | 98595 |
| TCP_IP-DoS-TCP | 380384 | 82096 |
| TCP_IP-DoS-UDP | 566950 | 137553 |

## WUSTL-EHMS-2020

- Kayıt: **16318**; sütun: 45.
- Normal/saldırı: 14272 / 2046.
- Kategoriler: `{'normal': 14272, 'Data Alteration': 922, 'Spoofing': 1124}`.
- SHA-256: `8359da96154fa60247df9d75e52d232077acb9886c09c36de2a0aaaee6cf2c25`; boyut: 3946888 bayt.
- Tam satır/özellik ek tekrarları: 0 / 0.
- Eksik hücreler: `{}`.
- Label ve Attack Category model girdisi değildir ve özellik tekrarından dışlanmıştır.

## Doğrulama sınırı

Normal sayıları sağlayıcı bölmelerine aittir. Eğitimden doğrulama ayrılmadı; %1 FPR için gerçek doğrulama normal sayısı henüz yoktur.

Çakışma ve SrcMac sonuçları: [cakisma_raporu.md](cakisma_raporu.md).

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
