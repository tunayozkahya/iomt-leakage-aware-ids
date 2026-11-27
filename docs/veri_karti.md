# Veri kartı — 27 Kasım 2026 rapor özeti

Bu kart, Antigravity'nin `BIL718_Veri_Hazirlama/reports/veri_karti.md` ve `cakisma_raporu.md` (27 Kasım 2026, 04:49 TRT) belgelerinin özetidir. Sayılar dayanak JSON dosyaları ve analiz koduyla karşılaştırıldı; bu aktarım sırasında tüm ham CSV'ler yeniden taranmadı. Kaynak kimlikleri ve yöntem sınırları [çakışma raporundadır](cakisma_raporu.md). Bu bir model başarım sonucu değildir.

## CICIoMT2024 Wi-Fi/MQTT

Kapsam yalnız `WiFI_and_MQTT/attacks/CSV` altındaki 51 eğitim + 21 test = 72 `.pcap.csv` dosyasıdır; tüm CICIoMT2024 modalitelerini kapsamaz. Kaynak kayıtlarında toplam boyut 2.277.424.418 bayt ve tek ortak 45 sütunlu şema vardır. Etiket sütunu yoktur; sınıf/aile dosya adından türetilmiştir (19 aile, Benign dahil). Dosya adı etiketlemesi model girdisi değildir.

| Bölme | CSV | Kayıt | Benzersiz satır | Ek tekrar | Benign | Saldırı |
|---|---:|---:|---:|---:|---:|---:|
| Eğitim | 51 | 7.160.831 | 7.155.712 | 5.119 | 192.732 | 6.968.099 |
| Test | 21 | 1.614.182 | 1.612.117 | 2.065 | 37.607 | 1.576.575 |
| Toplam | 72 | 8.775.013 | — | 7.184 | 230.339 | 8.544.674 |

Eğitim/test arasında **195 ortak benzersiz satır vektörü** raporlanmıştır; tamamı `Recon-Port_Scan` ailesindedir. Bu vektörler testte 357, eğitimde 361 kayıt olarak bulunur. 195 sayısı ortak oturum, cihaz veya toplam tekrarlı kayıt sayısı değildir.

IP/MAC/port/zaman damgası/oturum kimliği sütunları raporlanan şemada yoktur. Bu durum dolaylı sızıntının veya fiziksel cihaz/oturum çakışmasının olmadığını kanıtlamaz; bunlar bu CSV denetiminde ölçülmemiştir. Eksik/NaN/Inf taramasında 0 raporlanmıştır; kullanılan metin taramasının sınırları ayrıca belirtilmiştir.

## WUSTL-EHMS-2020 — ayrı analiz

Kaynak raporundaki dosya `wustl-ehms-2020_with_attacks_categories.csv`: 3.946.888 bayt, 16.318 kayıt ve 45 sütun. SHA-256: `8359da96154fa60247df9d75e52d232077acb9886c09c36de2a0aaaee6cf2c25`.

- `Label=0`: 14.272 normal; `Label=1`: 2.046 saldırı (1.124 Spoofing, 922 Data Alteration).
- Tam satır ve etiket sütunları dışındaki özellik tekrarları 0; çelişkili özellik vektörleri 0; eksik/bozuk kayıtlar 0 olarak raporlanmıştır.
- `SrcMac` iki tekil değere sahiptir: bir değer yalnız normal, diğeri yalnız saldırı sınıfındadır. Sınıflar arası ortak değer 0'dır. **Bu dosyada kaynak MAC etiketi tam ayıran bir vekildir.** Ham MAC değerleri burada yayımlanmaz. Bu gözlem yeni trafik için genelleme kanıtı değildir.
- `Sport`: 16.314 tekil değer ve sınıflar arası 0 ortak değer. `SrcAddr`, `DstAddr`, `Dport`, `DstMac`, `Dir`, `SrcGap`, `DstGap` sabittir; ham adresler yayımlanmaz.
- `Label` ve `Attack Category` hedef bilgisi taşır; model özelliği olarak kullanılmamalıdır. Kimlik alanlarının değerlendirilmesi mevcut AS1 protokolüne tabidir; bu belge yeni deney kararı koymaz.

WUSTL için train/test ayrımı bu denetimde oluşturulmamıştır. İki veri seti birleştirilmemiştir. Lisans/erişim koşulları, dosya adı etiket manifesti, cihaz/oturum bilgisi ve nihai özellik kararları ayrıca tamamlanmalıdır.
