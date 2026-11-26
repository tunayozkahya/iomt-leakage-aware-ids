# 27 Kasım 2026 Codex teslim raporu

Durum: Yerel doğrulama tamamlandı; GitHub işlemleri kullanıcı onayı ve kimlik doğrulaması bekliyor.

## Ortam ve komutlar
Mevcut proje, verilen çalışma klasörünün içindeki iomt-leakage-aware-ids alt klasöründedir. Yeniden oluşturulmadı.
Python 3.11.5 (Anaconda) kullanıldı. Windows build 26300; kayıt defteri ürün adı eski Windows 10 adını gösteriyor, işletim sistemi adı bağımsız doğrulanamadı.

```powershell
py -3.11 --version
py -3.11 -m venv .venv
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts\00_csv_basliklari.py --data-dir examples\demo_train
.\.venv\Scripts\python.exe scripts\01_veri_denetimi.py --train-dir examples\demo_train --test-dir examples\demo_test --label-column label --normal-label Benign --group-columns session_id --output-dir results\demo
```

py başlatıcısı kayıtlı Python bulamadı. Aynı 3.11 sürüm ailesindeki mevcut python ile venv oluşturuldu. Ortam oluşturma tamamlanmadan yapılan ilk pip çağrısı modül bulunamadı hatası verdi; oluşturma tamamlandıktan sonra kurulum başarıyla tekrarlandı.
Gerçek test sonucu: **11 passed in 2.37s**. Başarısız test yok. Araştırma kodu değiştirilmedi.

## Sentetik denetim
results/demo/audit.json ve veri_karti.md incelendi. Eğitim/test 4/3; Benign 2/1; Attack 2/2; ortak benzersiz özellik satırı 1; ortak oturum 2; bölme içi ek tekrarlar 0/0; çelişkili etiket 0. Bunlar tamamen sentetik örnektir, CICIoMT2024 veya WUSTL-EHMS-2020 sonucu değildir.

Şema eşitliği, yinelenen başlık, eksik/fazla alan, boş etiket kontrolleri mevcut. Sütun sırasından bağımsız hash etiket dışındaki ham metin değerlerini kullanır. 1 ve 1.0 farklı sayılır; kimlik değişmiş aynı trafik yakalanmayabilir. Grup eksikliği boş metin üzerinden belirlenir; nan/null gibi metinsel yer tutucular gerçek veri denetiminde ayrıca değerlendirilmelidir. Sütun adı taraması sızıntı kanıtı değildir. Başlık keşif betiği yalnız başlık gösterir, esas doğrulama denetim betiğindedir.

## Güvenlik ve teslim
Mevcut proje dosyaları incelendi; gerçek veri, PCAP, model çıktısı, .env, makale PDF veya büyük dosya bulunmadı (venv bağımlılıkları hariç). Anahtar/parola desen taramasında eşleşme çıkmadı; bu tarama mutlak sır yokluğu garantisi değildir. Üst klasördeki Word ve diğer teslim belgeleri gönderim kapsamına alınmadı.
.gitignore içine .env.*, PDF/DOCX ve ek model biçimleri eklendi. Yalnız iki sentetik examples CSV dosyası izinli. results/demo ve .venv gönderilmeyecek.
README, requirements, deney ayarları, protokol, veri kartı şablonu, scripts, tests ve CI dosyası mevcut. github.txt halen dürüst bir yer tutucudur.

## GitHub ve eksikler
- GitHub CLI PATH ve standart kurulum konumunda bulunamadı; hesap erişimi doğrulanamadı.
- Depo adresi: henüz doğrulanmadı. Aynı adlı uzak depo varlığı kontrol edilemedi.
- PRIVATE görünürlük: hedeflenen zorunlu ayar; henüz doğrulanmadı.
- Son commit: yok; kullanıcı talebine uygun olarak onay öncesi git init/commit/push yapılmadı.
- GitHub Actions: uzakta çalıştırılmadı; mevcut akış Python 3.11 ile pytest çalıştıracak. Yerel 11 test geçti.
- Danışman daveti: gönderilmedi; kullanıcı adı ve açık davet onayı bekleniyor.
- Eksikler: CLI kurulumu/giriş, hesap ve aynı adlı depo kontrolü, gönderim onayı, private depo ve commit/push, URL doğrulama ve github.txt güncellemesi, Actions doğrulama, danışman daveti.
- Model eğitilmedi; gerçek veri analizi yapılmadı; protokol-v1 etiketi oluşturulmadı.

## Gönderim için önerilen dosyalar
- .gitignore
- 27_KASIM_CODEX_TESLIM_RAPORU.md
- github.txt
- KOD_KONTROL_SONUC.txt
- KURULUM_WINDOWS.txt
- README.md
- requirements-models.txt
- requirements.txt
- .github\workflows\ci.yml
- configs\deney.yaml
- docs\27_kasim_teslim_kontrol.md
- docs\kaynakca_denetimi.md
- docs\protokol.md
- docs\SENTETIK_DEMO_VERI_KARTI.md
- docs\veri_karti.md
- examples\demo_test\mini.csv
- examples\demo_train\mini.csv
- scripts\00_csv_basliklari.py
- scripts\01_veri_denetimi.py
- src\__init__.py
- src\audit_utils.py
- tests\test_audit_integration.py
- tests\test_audit_utils.py
- data/.gitkeep
- results/.gitkeep
