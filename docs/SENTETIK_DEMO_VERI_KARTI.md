# Veri kartı – betik tarafından üretilen denetim

- Durum: **full_csv_row_audit**
- Eğitim/test satırları: **4 / 3**
- Normal satırlar (eğitim/test): **2 / 1**
- Normal kabul edilen etiketler: `['Benign']`
- Eğitim sınıfları: `{'Attack': 2, 'Benign': 2}`
- Test sınıfları: `{'Attack': 2, 'Benign': 1}`
- İki bölmede ortak BENZERSİZ özellik satırı hash'i: **1**
- Eğitim bölmesindeki ek tekrar sayısı: **0**
- Test bölmesindeki ek tekrar sayısı: **0**
- Çelişkili etiketli benzersiz özellik hash'i: **0**
- Ortak grup sayısı: **2**
- Şüpheli isim taşıyan sütunlar: `['flow_id', 'session_id']`

## Kaynak dosyaları

| Bölme | CSV | SHA-256 | İncelenen satır |
|---|---|---|---:|
| train | `mini.csv` | `74439103c37417a1f1a3b791b418c7cb3a721a7d7fde844518bfc605c9628af0` | 4 |
| test | `mini.csv` | `20ad065d7454284dd0f7c522dcd3b41561b891ff25fabfcda14cb3d9f0fa3a8a` | 3 |

## Yorum sınırları

- Ortak hash, ham değerleri aynı olan özellik satırını gösterir; tek başına sahte korelasyonun tümünü kanıtlamaz.
- Kimlik/oturum sızıntısı yalnız sütun adı taramasıyla dışlanamaz. MAC/IP ve dolaylı vekiller ayrıca incelenmelidir.
- Grup alanı girilmediyse oturum/cihaz çakışması **test edilmedi**.
- `--max-rows` kullanılmışsa rapor **kısmi örneklem denetimidir**, tam veri raporu değildir.
- Bu betik herhangi bir train/validation bölmesi veya makine öğrenmesi eğitimi yapmaz.
