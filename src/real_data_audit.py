"""Read-only source audits, adapted from organize_and_verify_72/analyze_wustl.

No source paths, identifiers or row hashes are exported. No model or split is built.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from src.audit_utils import sha256_file

ROOT = Path(__file__).resolve().parents[1]
CODE_FILES = ["scripts/01_veri_denetimi.py", "src/real_data_audit.py",
              "src/audit_utils.py", "configs/ciciomt_labels.json"]
COMMAND = ('python scripts/01_veri_denetimi.py --real-data '
           '--ciciomt-root "$env:CICIOMT_ROOT" --wustl-file "$env:WUSTL_FILE" '
           '--output-dir docs')
LIMITS = """## Yöntem ve yorum sınırları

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
"""


def load_manifest(path: Path) -> list[dict]:
    records = json.loads(path.read_text(encoding="utf-8"))["files"]
    seen = set()
    for item in records:
        split, name, family, label = (item[k] for k in ("split", "filename", "family", "label"))
        match = re.fullmatch(r"(.+)_(train|test)\.pcap\.csv", name)
        if (split not in {"train", "test"} or not match or match[2] != split
                or "/" in name or "\\" in name or name in {".", ".."}
                or re.sub(r"\d+$", "", match[1]) != family
                or label not in (0, 1) or label != (0 if family == "Benign" else 1)):
            raise ValueError("Geçersiz dosya–etiket manifesti")
        if (split, name) in seen:
            raise ValueError("Manifestte yinelenen dosya")
        seen.add((split, name))
    if {x[0] for x in seen} != {"train", "test"}:
        raise ValueError("Manifest iki bölmeyi de içermeli")
    return records


def overlap(a: Counter, b: Counter) -> dict:
    shared = a.keys() & b.keys()
    return {"shared_unique_feature_rows": len(shared),
            "train_records_in_overlap": sum(a[k] for k in shared),
            "test_records_in_overlap": sum(b[k] for k in shared)}


def audit_ciciomt(root: Path, manifest: list[dict]) -> dict:
    expected = {f"{x['split']}/{x['filename']}" for x in manifest}
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*")
              if p.is_file() and p.suffix.lower() == ".csv"}
    if actual != expected:
        raise ValueError(f"CSV envanteri uyuşmuyor: eksik={len(expected-actual)}, fazla={len(actual-expected)}")
    counts = {s: Counter() for s in ("train", "test")}
    benign = {s: Counter() for s in counts}
    summaries = {s: {"rows": 0, "normal_rows": 0, "class_distribution": Counter(),
                      "family_distribution": Counter()} for s in counts}
    files, schema = [], None
    for item in manifest:
        split, name = item["split"], item["filename"]
        path = root / split / name
        digest, local = hashlib.sha256(), Counter()
        missing = 0
        with path.open("rb") as stream:
            header = stream.readline()
            digest.update(header)
            columns = header.decode("utf-8-sig").strip().split(",")
            if len(columns) != 45 or len(set(columns)) != 45 or any(not c for c in columns):
                raise ValueError(f"Geçersiz 45 özellik başlığı: {name}")
            if schema is not None and columns != schema:
                raise ValueError(f"Sütun sırası/şeması uyuşmazlığı: {name}")
            schema = columns
            for raw in stream:
                digest.update(raw)
                line = raw.strip()
                if not line:
                    continue
                if b'"' in line or line.count(b",") != 44:
                    raise ValueError(f"Desteklenmeyen veya bozuk CSV kaydı: {name}")
                lower = line.lower()
                if (b",," in line or line.startswith(b",") or line.endswith(b",")
                        or b"nan" in lower or b"inf" in lower):
                    missing += 1
                local[hashlib.blake2b(line, digest_size=16).digest()] += 1
        rows = sum(local.values())
        if not rows:
            raise ValueError(f"Boş veri: {name}")
        counts[split].update(local)
        if item["label"] == 0:
            benign[split].update(local)
            summaries[split]["normal_rows"] += rows
        summaries[split]["rows"] += rows
        summaries[split]["class_distribution"][str(item["label"])] += rows
        summaries[split]["family_distribution"][item["family"]] += rows
        files.append({**item, "size_bytes": path.stat().st_size, "sha256": digest.hexdigest(),
                      "rows": rows, "duplicate_feature_rows_excess": rows-len(local),
                      "missing_or_nonfinite_rows": missing})
    for split, counter in counts.items():
        summaries[split]["unique_feature_rows"] = len(counter)
        summaries[split]["duplicate_feature_rows_excess"] = sum(counter.values())-len(counter)
    # A benign vector conflicts if any occurrence in either split has attack label.
    benign_keys = benign["train"].keys() | benign["test"].keys()
    conflicts = sum(any(counts[s][k] > benign[s][k] for s in counts) for k in benign_keys)
    return {"dataset": "CICIoMT2024", "status": "full_source_audit", "files": files,
            "feature_columns": schema, **summaries,
            "overlap": overlap(counts["train"], counts["test"]),
            "binary_conflicting_feature_hashes": conflicts,
            "device_session_overlap": None}


def audit_wustl(path: Path) -> dict:
    rows, features, labels, categories = Counter(), Counter(), Counter(), Counter()
    feature_labels = defaultdict(set)
    mac_labels = defaultdict(Counter)
    missing = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        columns = next(reader, [])
        required = {"Label", "Attack Category", "SrcMac"}
        if not required <= set(columns) or len(columns) != len(set(columns)) or any(not c for c in columns):
            raise ValueError("WUSTL hedef/kimlik sütunları eksik veya yinelenmiş")
        indexes = [i for i, c in enumerate(columns) if c not in {"Label", "Attack Category"}]
        li, ci, mi = (columns.index(c) for c in ("Label", "Attack Category", "SrcMac"))
        for row in reader:
            if len(row) != len(columns):
                raise ValueError("WUSTL bozuk kayıt")
            label, category = row[li].strip(), row[ci].strip()
            if label not in {"0", "1"} or not category:
                raise ValueError("WUSTL bilinmeyen/boş etiket")
            rows[tuple(row)] += 1
            vector = tuple(row[i] for i in indexes)
            features[vector] += 1
            feature_labels[vector].add(label)
            labels[label] += 1
            categories[category] += 1
            if not row[mi].strip():
                raise ValueError("WUSTL boş SrcMac")
            mac_labels[row[mi]][label] += 1
            for c, value in zip(columns, row):
                if value.strip().lower() in {"", "?", "nan", "none", "null", "inf", "-inf", "+inf"}:
                    missing[c] += 1
    total = sum(rows.values())
    if not total:
        raise ValueError("WUSTL boş veri")
    # Only cardinalities are released: no MAC values or pseudonymous per-MAC rows.
    by_label = {label: {m for m, c in mac_labels.items() if c[label]} for label in labels}
    return {"dataset": "WUSTL-EHMS-2020", "status": "full_source_audit",
            "file": {"filename": path.name, "sha256": sha256_file(path), "size_bytes": path.stat().st_size},
            "rows": total, "columns": columns, "feature_columns": [columns[i] for i in indexes],
            "excluded_target_columns": ["Label", "Attack Category"],
            "class_distribution": labels, "category_distribution": categories,
            "exact_duplicate_rows_excess": total-len(rows),
            "feature_duplicate_rows_excess": total-len(features),
            "conflicting_feature_vectors": sum(len(v)>1 for v in feature_labels.values()),
            "missing_cells_by_column": missing, "train_test_overlap": None,
            "srcmac_label_relationship": {
                "unique_values": len(mac_labels),
                "unique_values_by_label": {k: len(v) for k, v in sorted(by_label.items())},
                "values_in_both_binary_classes": len(by_label.get("0", set()) & by_label.get("1", set())),
                "values_with_multiple_labels": sum(len(c)>1 for c in mac_labels.values()),
                "each_value_has_single_label": all(len(c)==1 for c in mac_labels.values())}}


def code_identity() -> dict:
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    dirty = subprocess.check_output(["git", "status", "--porcelain", "--", *CODE_FILES],
                                    cwd=ROOT, text=True).strip()
    if dirty:
        raise ValueError("Denetim kodu/etiket manifesti önce commit edilmeli")
    return {"code_commit": commit, "source_sha256": {p: sha256_file(ROOT/p) for p in CODE_FILES},
            "command": COMMAND}


def render_reports(report: dict) -> tuple[str, str]:
    c, w = report["ciciomt"], report["wustl"]
    t, e, o = c["train"], c["test"], c["overlap"]
    intro = (f"Kod commit'i: `{report['provenance']['code_commit']}`\n\n"
             "Bu belge scripts/01_veri_denetimi.py --real-data tarafından gerçek kaynaklardan üretilmiştir.\n"
             "Kaynak konumlarını CICIOMT_ROOT ve WUSTL_FILE ortam değişkenlerinde yerel olarak tanımlayın.\n"
             "Kişisel yollar depoya kaydedilmez. Komut depo kökünde çalıştırılır:\n\n"
             f"```powershell\n{COMMAND}\n```\n\n"
             "Kaynaklar: [CICIoMT2024](https://www.unb.ca/cic/datasets/iomt-dataset-2024.html), "
             "[WUSTL](https://www.cs.wustl.edu/~jain/ehms/index.html). "
             "Ham verilerin yeniden dağıtımı yapılmaz; sağlayıcı koşulları geçerlidir.\n\n"
             "Makine çıktısı: [veri_denetimi.json](veri_denetimi.json). "
             "Dosya–etiket ve SHA-256 manifesti: [kaynak_manifesti.json](kaynak_manifesti.json).\n\n")
    card = "# Gerçek veri kartı — 4 Aralık 2026\n\n" + intro
    card += "## CICIoMT2024 Wi-Fi/MQTT\n\n| Bölme | Dosya | Kayıt | Normal (0) | Saldırı (1) | Ek tekrar |\n|---|---:|---:|---:|---:|---:|\n"
    for split in ("train", "test"):
        s = c[split]
        card += f"| {split} | {sum(f['split']==split for f in c['files'])} | {s['rows']} | {s['normal_rows']} | {s['class_distribution'].get('1', 0)} | {s['duplicate_feature_rows_excess']} |\n"
    total, normal = t["rows"]+e["rows"], t["normal_rows"]+e["normal_rows"]
    card += (f"\nToplam **{total}** kayıt; **{normal}** normal (%{100*normal/total:.4f}); "
             f"{sum(f['size_bytes'] for f in c['files'])} bayt. "
             f"Eksik/NaN/Inf içeren bildirilen satır: {sum(f['missing_or_nonfinite_rows'] for f in c['files'])}.\n\n"
             "### Saldırı ailesi dağılımları\n\n| Aile | Train | Test |\n|---|---:|---:|\n")
    for family in sorted(t["family_distribution"].keys() | e["family_distribution"].keys()):
        card += f"| {family} | {t['family_distribution'].get(family, 0)} | {e['family_distribution'].get(family, 0)} |\n"
    card += (f"\n## WUSTL-EHMS-2020\n\n- Kayıt: **{w['rows']}**; sütun: {len(w['columns'])}.\n"
             f"- Normal/saldırı: {w['class_distribution'].get('0', 0)} / {w['class_distribution'].get('1', 0)}.\n"
             f"- Kategoriler: `{dict(w['category_distribution'])}`.\n"
             f"- SHA-256: `{w['file']['sha256']}`; boyut: {w['file']['size_bytes']} bayt.\n"
             f"- Tam satır/özellik ek tekrarları: {w['exact_duplicate_rows_excess']} / {w['feature_duplicate_rows_excess']}.\n"
             f"- Eksik hücreler: `{dict(w['missing_cells_by_column'])}`.\n"
             "- Label ve Attack Category model girdisi değildir ve özellik tekrarından dışlanmıştır.\n\n"
             "## Doğrulama sınırı\n\nNormal sayıları sağlayıcı bölmelerine aittir. Eğitimden doğrulama ayrılmadı; "
             "%1 FPR için gerçek doğrulama normal sayısı henüz yoktur.\n\n"
             "Çakışma ve SrcMac sonuçları: [cakisma_raporu.md](cakisma_raporu.md).\n\n" + LIMITS)
    collision = "# Çakışma ve etiket vekili denetimi — 4 Aralık 2026\n\n" + intro
    collision += ("## CICIoMT2024\n\n| Ölçüm | Sonuç |\n|---|---:|\n"
                  f"| Ortak benzersiz özellik hash'i | {o['shared_unique_feature_rows']} |\n"
                  f"| Bu hash'leri taşıyan train kayıtları | {o['train_records_in_overlap']} |\n"
                  f"| Bu hash'leri taşıyan test kayıtları | {o['test_records_in_overlap']} |\n"
                  f"| Train ek tekrar | {t['duplicate_feature_rows_excess']} |\n"
                  f"| Test ek tekrar | {e['duplicate_feature_rows_excess']} |\n"
                  f"| İkili normal/saldırı etiket çelişkisi | {c['binary_conflicting_feature_hashes']} |\n\n"
                  "Benzersiz vektör sayısı kayıt çokluğuyla aynı değildir. Satır silme veya yeniden bölme uygulanmadı. "
                  "Bütün saldırı aileleri arasında çok sınıflı etiket çelişkisi bu ikili kontrolün kapsamı dışındadır.\n\n"
                  "## WUSTL\n\n")
    rel = w["srcmac_label_relationship"]
    collision += (f"SrcMac benzersiz değer sayısı: **{rel['unique_values']}**; sınıf başına değer sayıları: "
                  f"`{rel['unique_values_by_label']}`. İki sınıfta ortak değer: **{rel['values_in_both_binary_classes']}**; "
                  f"birden fazla etiket taşıyan değer: **{rel['values_with_multiple_labels']}**.\n\n"
                  "Bu dosyadaki ayrışma etiket vekili riski olarak incelenmelidir; genelleme veya nedensellik kanıtı değildir. "
                  f"Hedef dışı özellik vektörlerinde etiket çelişkisi: {w['conflicting_feature_vectors']}. "
                  "Tek CSV için eğitim/test çakışması 0 olarak raporlanmaz.\n\n" + LIMITS)
    return card, collision


def main(argv=None) -> None:
    p = argparse.ArgumentParser(description="Gerçek kaynakları değiştirmeden tam veri denetimi")
    p.add_argument("--real-data", action="store_true", required=True)
    p.add_argument("--ciciomt-root", type=Path, required=True)
    p.add_argument("--wustl-file", type=Path, required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args(argv)
    try:
        provenance = code_identity()
        manifest = load_manifest(ROOT / "configs/ciciomt_labels.json")
        c = audit_ciciomt(args.ciciomt_root, manifest)
        w = audit_wustl(args.wustl_file)
        report = {"provenance": provenance, "ciciomt": c, "wustl": w}
        card, collisions = render_reports(report)
        # Do not allow outputs inside a raw source directory.
        out = args.output_dir.resolve()
        if out.is_relative_to(args.ciciomt_root.resolve()) or out.is_relative_to(args.wustl_file.resolve().parent):
            raise ValueError("Çıktı klasörü ham kaynakların dışında olmalı")
        out.mkdir(parents=True, exist_ok=True)
        for name, data in [("veri_denetimi.json", report), ("kaynak_manifesti.json", {
                "provenance": provenance, "ciciomt": c["files"], "wustl": w["file"]})]:
            (out/name).write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        (out/"veri_karti.md").write_text(card, encoding="utf-8")
        (out/"cakisma_raporu.md").write_text(collisions, encoding="utf-8")
        print(json.dumps({"code_commit": provenance["code_commit"], "ciciomt_overlap": c["overlap"],
                          "ciciomt_rows": c["train"]["rows"]+c["test"]["rows"],
                          "wustl_rows": w["rows"]}, indent=2))
    except (ValueError, OSError, UnicodeError, csv.Error, KeyError, subprocess.CalledProcessError) as exc:
        p.exit(2, f"Veri denetimi başarısız ({type(exc).__name__}); kaynak şemasını, manifesti ve erişimi kontrol edin.\n")


if __name__ == "__main__":
    main()
