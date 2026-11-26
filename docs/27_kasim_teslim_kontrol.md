# 27 Kasım 2026 – Yazılım teslim kontrolü

## Yerelde tamamlananlar
- [x] Tekrarlanabilir proje klasörleri, README, .gitignore ve sabit test bağımlılıkları.
- [x] `docs/protokol.md`: AS1–AS3, ölçümler, önerilen eşikler ve metodoloji.
- [x] `configs/deney.yaml`: beş model, 5 tohum, %1 ve %5 FPR, arama bütçesi taslağı.
- [x] `scripts/00_csv_basliklari.py`: CSV başlıklarını ve gerçek etiket alanını bulur.
- [x] `scripts/01_veri_denetimi.py`: dosya SHA-256, sınıf sayıları, tam satır tekrarları, farklı etiketli kopyalar ve grup çakışmaları.
- [x] Küçük **yapay/temsili** veriyle uçtan uca örnek çalışma.
- [x] 20 otomatik test, GitHub Actions otomatik test akışı.
- [x] `docs/veri_karti.md`: gerçek veri gelene kadar boş şablon.
- [x] Üç bölme çakışması ve şüpheli sütun filtreleme kontrolleri; resmî WUSTL indirme/PDF adlandırma araçları.

## Dış bağlantı veya gerçek veri gerektirenler
- [ ] GitHub'da **private** repo oluşturuldu; danışman GitHub collaborator olarak davet edildi.
- [ ] Gerçek depo URL'si `github.txt` içine yazıldı.
- [ ] CICIoMT2024 ve WUSTL-EHMS-2020 araştırma verileri resmî kaynaklarından indirildi.
- [ ] Gerçek dosyaların etiket/grup alanları belirlendi ve veri kartına yazıldı.
- [ ] Gerçek satır/oturum örtüşmeleri ölçüldü (4 Aralık öncesi).

## Sınırlar
- Bu depo **model eğitmiş değildir**. Test sayıları yalnızca kodun sentetik veride doğru çalıştığını gösterir.
- `--max-rows` kullanılırsa rapor kısmi olur. Önceden etiket ya da grup adını varsaymayın.
- `protokol-v1` **henüz dondurulmadı**; veri denetimi ve hocanın protokol incelemesinden sonra, bağımsız testten önce dondurulacak.
- Makale bibliyografyasının doğrulanması ayrı Word belgesinde yürütülmektedir; kod deposu tamamlandı demek akademik teslimin tümü tamamlandı demek değildir.
