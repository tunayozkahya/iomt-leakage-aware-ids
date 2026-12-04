#!/usr/bin/env python3
"""BIL718 4 Aralık 2026 Teslim Belgesi güncelleme betiği.

Kullanım:
  python belge_guncelle_04_aralik.py \
    --input "BIL718_27_Kasim_Kapakli_Tek_Font_Dogal_Akademik.docx" \
    --output "BIL718_04_Aralik_Teslim_Belgesi.docx"
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from pathlib import Path
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def set_paragraph_text_preserve_style(paragraph, new_text: str) -> None:
    """Paragrafın mevcut ilk run biçimlendirmesini koruyarak metnini günceller."""
    runs = paragraph.runs
    if runs:
        first_rpr = deepcopy(runs[0]._r.find(qn("w:rPr")))
        for r in list(paragraph._p.findall(qn("w:r"))):
            paragraph._p.remove(r)
        new_r = paragraph.add_run(new_text)
        if first_rpr is not None:
            old_rpr = new_r._r.find(qn("w:rPr"))
            if old_rpr is not None:
                new_r._r.remove(old_rpr)
            new_r._r.insert(0, first_rpr)
    else:
        paragraph.text = new_text


def set_cell_text_preserve_style(cell, new_text: str) -> None:
    """Hücrenin ilk paragrafının run biçimlendirmesini koruyarak metnini günceller."""
    if not cell.paragraphs:
        cell.text = new_text
        return
    p = cell.paragraphs[0]
    set_paragraph_text_preserve_style(p, new_text)
    for extra_p in list(cell.paragraphs)[1:]:
        p_el = extra_p._p
        p_el.getparent().remove(p_el)


def insert_paragraph_after(paragraph, text: str):
    """Belirtilen paragraftan hemen sonra aynı stil ve run biçimiyle yeni paragraf ekler."""
    new_p = OxmlElement("w:p")
    pPr = paragraph._p.find(qn("w:pPr"))
    if pPr is not None:
        new_p.append(deepcopy(pPr))
    new_r = OxmlElement("w:r")
    runs = paragraph.runs
    if runs:
        rPr = runs[0]._r.find(qn("w:rPr"))
        if rPr is not None:
            new_r.append(deepcopy(rPr))
    t = OxmlElement("w:t")
    t.text = text
    new_r.append(t)
    new_p.append(new_r)
    paragraph._p.addnext(new_p)
    # python-docx Paragraph sarmalayıcısı döndür
    from docx.text.paragraph import Paragraph
    return Paragraph(new_p, paragraph._parent)


def update_document(input_path: Path, output_path: Path) -> dict:
    doc = Document(str(input_path))
    stats = {"updated_paragraphs": 0, "updated_tables": 0}

    # 1. Kapak tarihi ve genel terminoloji düzeltmeleri
    for p in doc.paragraphs:
        txt = p.text
        if not txt.strip():
            continue

        # Kapak tarihi
        if "27 Kasım 2026" in txt and len(txt.strip()) < 30:
            set_paragraph_text_preserve_style(p, "4 Aralık 2026")
            stats["updated_paragraphs"] += 1
            continue

        # Enerji tasarrufu ifadesini kaldır (AS3)
        if "hız veya enerji tasarrufu iddia edilmeyecektir" in txt:
            new_txt = txt.replace("hız veya enerji tasarrufu iddia edilmeyecektir", "hız veya kaynak verimliliği üstünlüğü iddia edilmeyecektir")
            new_txt = new_txt.replace("kaynak maliyetindeki", "kaynak verimliliğindeki").replace("Kaynak maliyetindeki", "Kaynak verimliliğindeki")
            set_paragraph_text_preserve_style(p, new_txt)
            stats["updated_paragraphs"] += 1
            continue

        # Terminoloji tutarlılığı: kaynak maliyeti -> kaynak verimliliği
        if "kaynak maliyeti" in txt or "Kaynak maliyeti" in txt:
            new_txt = txt.replace("düşük kaynak maliyeti", "yüksek kaynak verimliliği")
            new_txt = new_txt.replace("kaynak maliyetini", "kaynak verimliliğini")
            new_txt = new_txt.replace("kaynak maliyetindeki", "kaynak verimliliğindeki")
            new_txt = new_txt.replace("Kaynak maliyetinde", "Kaynak verimliliğinde")
            set_paragraph_text_preserve_style(p, new_txt)
            stats["updated_paragraphs"] += 1

    # 2. AS2 paragrafını normal sınıf %2,625 ve ~38.546 planlama hesabı ile güncelle
    for p in doc.paragraphs:
        if p.text.startswith("AS2 — Yanlış alarm sınırı model tercihini değiştiriyor mu?"):
            new_as2 = (
                "AS2 — Yanlış alarm sınırı model tercihini değiştiriyor mu? Her modelin karar eşiği yalnız "
                "eğitimden ayrılmış doğrulama kümesinde %1 ve %5 FPR hedefleri gözetilerek seçilecek, ardından "
                "eşik değiştirilmeksizin kilitli test kümesine uygulanacaktır. Gerçekleşen FPR, saldırı duyarlılığı "
                "(recall), normal sınıf kesinliği ve %95 güven aralıkları birlikte raporlanacaktır. CICIoMT2024’te "
                "normal sınıf toplam kayıtların yaklaşık %2,625’ini (230.339 / 8.775.013) oluşturmaktadır; her kaydı "
                "saldırı sayan varsayımsal bir model yaklaşık %97,38 doğruluk elde edebilse de %100 FPR üretecektir. "
                "Bu nedenle FPR ve normal sınıf kesinliği temel yorum ölçütleridir. Sağlayıcı eğitimindeki 192.732 "
                "normal kaydın %20 doğrulama oranıyla yaklaşık 38.546 normal doğrulama kaydına karşılık gelmesi "
                "yalnız planlama hesabıdır; gerçek doğrulama bölmesi henüz oluşturulmamıştır. Normal doğrulama "
                "örnek sayısı 2.000’in altında kalırsa %1 FPR hedefi keşifsel olarak raporlanacaktır. Duyarlılıktaki "
                "0,02 mutlak fark ön pratik önem eşiğidir."
            )
            set_paragraph_text_preserve_style(p, new_as2)
            stats["updated_paragraphs"] += 1
            break

    # 3. Bölüm 4 (Deney yöntemi ve yeniden üretilebilirlik) gerçek veri & GitHub güncellemesi
    for i, p in enumerate(doc.paragraphs):
        if p.text.startswith("Veri hazırlığının ilk aşamasında her iki veri setinin kaynak dosyaları"):
            new_p4_1 = (
                "Veri hazırlığının ilk aşamasında her iki veri setinin kaynak dosyaları, boyutları ve SHA-256 özetleri "
                "kaydedilmiş; gerçek veri denetimi GitHub deposundaki tek bir yeniden üretilebilir betikle "
                "(scripts/01_veri_denetimi.py --real-data ve src/real_data_audit.py) doğrulanmıştır. "
                "CICIoMT2024’ün Wi-Fi/MQTT bölümünde 51 eğitim ve 21 test olmak üzere 72 CSV dosyası (72/72 SHA-256 "
                "bütünlük kontrolü) bulunmaktadır; toplam 8.775.013 kaydın 7.160.831’i eğitim (192.732 normal) ve "
                "1.614.182’si test (37.607 normal) bölmesindedir (toplam 230.339 normal kayıt, %2,625). Eğitim kümesinde "
                "5.119, test kümesinde 2.065 fazla tekrar saptanmış; eğitim ve test arasında 195 ortak benzersiz özellik "
                "vektörü (eğitimde 361, testte 357 kayıt) belirlenmiştir. WUSTL-EHMS-2020 dosyasında 16.318 kayıt ve 45 "
                "sütun bulunmaktadır: 14.272 normal ve 2.046 saldırı (1.124 Spoofing, 922 Data Alteration); tam satır "
                "ve hedef sütunları çıkarılmış özellik tekrarları 0’dır ve SrcMac değerlerinin sınıflar arasında "
                "birebir ayrıştığı doğrulanmıştır. Satır eşitliği kontrolleri metinsel kayıt eşitliğine dayanmaktadır; "
                "sayısal eşdeğerlik anlamına gelmez. CICIoMT2024 özellik CSV’lerinde IP/MAC veya oturum kimliği "
                "bulunmadığından cihaz/oturum bağımsızlığı kanıtlanamamaktadır. Henüz hiçbir model eğitimi, performans "
                "ölçümü veya kaynak tüketimi ölçümü gerçekleştirilmemiştir."
            )
            set_paragraph_text_preserve_style(p, new_p4_1)
            stats["updated_paragraphs"] += 1

        if p.text.startswith("Bütün sonuçların hangi kod sürümü, ayar dosyası"):
            new_p4_4 = (
                "Bütün sonuçların hangi kod sürümü, ayar dosyası ve veri dosyalarıyla üretildiği GitHub sürüm "
                "kontrolüyle izlenmektedir (https://github.com/tunayozkahya/iomt-leakage-aware-ids). Kod, testler ve "
                "protokol commit’i 57ce271ec0c90f1e5dbb729ccfc118c704b7695e; gerçek veri denetim çıktıları commit’i "
                "fb8bcae5ceacac7c10ce02ecf7eddfe708826d74 olarak ayrı sürümlenmiştir. Depoda configs/ciciomt_labels.json "
                "(dosya–etiket sözleşmesi), docs/veri_karti.md, docs/cakisma_raporu.md, docs/kaynak_manifesti.json, "
                "docs/veri_denetimi.json ve docs/protokol.md yer almaktadır. 37/37 yazılım testi yerel ortamda ve "
                "GitHub Actions (runs/47222182156) üzerinde başarılıdır; bu testler kod doğruluğunu sınar, model "
                "performans sonucu değildir. Danışmana collaborator daveti gönderilmiş olup kabul beklemektedir. "
                "Ham CSV/PCAP dosyaları depoya yüklenmeyecektir; test öncesi kilitli protokol protokol-v1 etiketiyle "
                "dondurulacaktır."
            )
            set_paragraph_text_preserve_style(p, new_p4_4)
            stats["updated_paragraphs"] += 1

    # 4. AS1–AS3 Tablosu (Tablo 0) güncellemesi
    if len(doc.tables) >= 1:
        t0 = doc.tables[0]
        if len(t0.rows) >= 4:
            set_cell_text_preserve_style(
                t0.rows[1].cells[2],
                "Saldırı sınıfı F1, PR-AUC; model sıralaması; destekleyici %1 FPR’de recall",
            )
            set_cell_text_preserve_style(
                t0.rows[2].cells[2],
                "Test recall@FPR, gerçekleşen FPR, normal sınıf kesinliği ve %95 GA",
            )
            set_cell_text_preserve_style(
                t0.rows[3].cells[2],
                "Eğitim süresi, tekil/toplu CPU tahmin gecikmesi, tepe RAM, model boyutu, akış/sn",
            )
            set_cell_text_preserve_style(
                t0.rows[3].cells[3],
                "Tekrarlı CPU ölçümleri ve güven aralıkları. |ΔF1| ≤ 0,01 betimsel yakınlık, "
                "kaynak verimliliğinde ≥ %20 fark aday pratik önem marjıdır. İstatistiksel eşdeğerlik göstermez.",
            )
            stats["updated_tables"] += 1

    # 5. Çalışma Takvimi Tablosu (Tablo 1) güncellemesi
    if len(doc.tables) >= 2:
        t1 = doc.tables[1]
        if len(t1.rows) >= 5:
            schedule = [
                (
                    "1–4 Aralık 2026",
                    "GitHub erişimi ve collaborator daveti; tek betikli gerçek veri denetimi, veri kartı ve SHA-256 manifesti; ayrıntılı yapay zekâ beyanı ve teslim düzeltmeleri.",
                    "Depo bağlantısı ve commit’ler; veri kartı; 26/26 makale PDF’si; güncellenmiş Word belgesi",
                ),
                (
                    "5–14 Aralık 2026",
                    "Eğitim/test çakışması ve özellik sızıntısı incelemesi; doğrulama ayrımı; normal sınıf sayısına göre nihai FPR kuralları; protokolün test öncesi dondurulması.",
                    "Denetim raporu; dondurulmuş protokol (protokol-v1)",
                ),
                (
                    "15–28 Aralık 2026",
                    "Beş modelin eşit arama bütçesiyle eğitimi; sızıntılı ve sızıntısız koşullar; %1 ve %5 FPR eşikleri; kilitli testte tek ölçüm.",
                    "AS1 ve AS2 deney sonuçları",
                ),
                (
                    "29 Aralık–15 Ocak 2027",
                    "CPU tahmin gecikmesi, tepe RAM ve model boyutu ölçümleri; WUSTL-EHMS-2020 ayrı analizi; bootstrap güven aralıkları; nihai proje raporu.",
                    "AS3 sonuçları; tamamlanmış proje raporu",
                ),
            ]
            for r_idx, (d_txt, i_txt, c_txt) in enumerate(schedule, start=1):
                set_cell_text_preserve_style(t1.rows[r_idx].cells[0], d_txt)
                set_cell_text_preserve_style(t1.rows[r_idx].cells[1], i_txt)
                set_cell_text_preserve_style(t1.rows[r_idx].cells[2], c_txt)
            stats["updated_tables"] += 1

    # 6. Bölüm 7 (Yapay zekâ kullanım beyanı) güncellemesi
    for p in doc.paragraphs:
        if p.text.startswith("Bu metnin hazırlanmasında destek amacıyla yapay zeka kullanılmıştır"):
            beyan_1 = (
                "Bu çalışmanın hazırlanmasında kullanılan yapay zekâ ve yazılım araçları görev kapsamlarına göre "
                "ayrıca beyan edilmektedir. OpenAI ChatGPT; araştırma tasarımı ve metodoloji tartışmaları, literatür "
                "karşılaştırması, akademik metnin düzenlenmesi ile araştırma soruları ve değerlendirme yaklaşımının "
                "geliştirilmesinde destek amacıyla kullanılmıştır."
            )
            set_paragraph_text_preserve_style(p, beyan_1)
            p2 = insert_paragraph_after(
                p,
                "OpenAI Codex; Python kodlarının geliştirilmesi, veri denetim betiklerinin (scripts/01_veri_denetimi.py, "
                "src/real_data_audit.py) hazırlanması, gerçek veri üzerinde denetimlerin çalıştırılması, 37/37 otomatik "
                "yazılım testi, GitHub sürüm kontrolü ve teknik dokümantasyonun oluşturulmasında kullanılmıştır. Google "
                "Antigravity; literatür PDF’lerinin bütünlük kontrolü, yasal açık erişim kaynaklarının temini, "
                "bibliyografik doğrulama, makalelerin tam metin üzerinden karşılaştırılması ve akademik belge "
                "düzenleme desteğinde kullanılmıştır.",
            )
            insert_paragraph_after(
                p2,
                "Word belgesinin programatik olarak güncellenmesi ve biçimlendirilmesinde python-docx kütüphanesi "
                "kullanılmıştır; python-docx bir yapay zekâ modeli değil, Python belge işleme kütüphanesidir. Otomatik "
                "araçlar tarafından üretilen veri sayıları ve hash değerleri depo betikleri ve JSON çıktılarıyla "
                "doğrulanmış; kaynakça künyeleri Crossref ve yayıncı kayıtlarıyla karşılaştırılmıştır. Kaynakların "
                "değerlendirilmesi ve çalışmanın bilimsel sorumluluğu araştırmacıya aittir.",
            )
            stats["updated_paragraphs"] += 1
            break

    # 7. Ek A Tablosu (Tablo 2): "Genel Değerlendirme ve Projeye Katkısı" (son sütun) kısaltma
    if len(doc.tables) >= 3:
        t2 = doc.tables[2]
        short_notes = {
            "Nasayreh": "Hibrit DL–ML bağlamı sağlar; bu projede yeniden üretilecek referans değildir.",
            "Hosain": "WUSTL-EHMS üzerinde XGBoost başarısının sızıntı bağlamıyla okunması gerektiğini gösterir.",
            "Rahaman": "WUSTL-EHMS etiket sızıntısı denetiminin zorunlu dayanağı ve doğrudan yakın çalışmadır.",
            "Zayed": "Ensemble ve sınıf dengeleme stratejileri için karşılaştırma bağlamıdır.",
            "Doménech": "Genel IoT ve IoMT dağılım farkını göstererek dış geçerlilik sınırlarını gerekçelendirir.",
            "Almaslukh": "CICIoMT2024 üzerinde az özellik ve RF ile kaynak verimliliği bağlamını sunar.",
            "Palaniappan ve Sengan (2026b)": "Az özellikle %1 FPR’de recall ölçümü açısından projemize en yakın çalışmalardandır.",
            "Samreen": "Görülmemiş saldırı ve dağılım kayması sınırlarını gösterir; ana deneyin dışında kalır.",
            "Tawfik": "CICIoMT2024 üzerinde kimlik/senaryo vekilleri ve sızıntı denetimi için doğrudan uyarıdır.",
            "Palaniappan ve Sengan (2026a)": "CICIoMT2024 üzerinde %1 FPR ve CPU gecikmesi ölçümü için temel referanstır.",
            "Sengan ve Shieh": "Çok kurumlu federatif öğrenme bağlamıdır; ana çalışma kapsamı dışındadır.",
            "Alkhattabi": "Karmaşık mimarilerin basit XGBoost’u her zaman geçmediğini gösterir.",
            "Adabara": "FPR ile operasyonel alarm müdahale iş akışının aynı şey olmadığını gösterir.",
            "Aparcana-Tasayco": "Edge-IoMT ortamında CPU gecikmesi ve model boyutu ölçümü motivasyonudur.",
            "Kristianto": "Hafif topluluk modelleriyle düşük boyutlu başarım bağlamı sağlar.",
            "Tanvir": "Graf tabanlı DL bağlamıdır; zaman/ilişki bilgisinin ayrı bir problem olduğunu gösterir.",
            "Wang": "Özdenetimli graf temsili bağlamıdır; denetimli tablo ML kapsamımızdan farklıdır.",
            "Shambharkar": "Farklı veri seti (WUSTL-HDRL-2024) nedeniyle WUSTL-EHMS ile doğrudan kıyaslanmaz.",
            "Al-Otaibi": "Kimlik doğrulama ve güven yönetimi kapsam dışıdır.",
            "Yempally": "BoT-IoT temelli bütünleşik mimaridir; SMOTE ve örneklem farkı eleştirel okunmalıdır.",
        }
        for row in t2.rows[1:]:
            if len(row.cells) == 6:
                title_txt = row.cells[0].text
                for key, short_val in short_notes.items():
                    if key in title_txt:
                        set_cell_text_preserve_style(row.cells[5], short_val)
                        break
        stats["updated_tables"] += 1

    doc.save(str(output_path))
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="BIL718 4 Aralık Word belgesi güncelleme betiği")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("BIL718_27_Kasim_Kapakli_Tek_Font_Dogal_Akademik.docx"),
        help="Kaynak 27 Kasım kapaklı Word belgesi",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parent / "BIL718_04_Aralik_Teslim_Belgesi.docx",
        help="Çıktı 4 Aralık Word belgesi",
    )
    args = parser.parse_args()
    stats = update_document(args.input, args.output)
    print(f"Olusturuldu: {args.output}")
    print(f"Istatistikler: {stats}")


if __name__ == "__main__":
    main()
