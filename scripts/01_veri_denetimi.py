#!/usr/bin/env python3
"""CICIoMT2024 CSV dosyalarının ilk kontrolü: veri SİLMEZ veya model EĞİTMEZ.

Kullanım:
  python scripts/01_veri_denetimi.py --train-dir data/ciciomt/train \\
    --test-dir data/ciciomt/test --label-column label \\
    --normal-label Benign --output-dir results/ciciomt_audit

Not: --label-column ve --normal-label gerçek CSV başlıklarına göre belirlenir.
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.audit_utils import (canonical_feature_columns, find_csv_files,
                             group_identifier, normalized_row_hash,
                             sha256_file, suspect_columns)

BATCH_SIZE = 2000
MISSING_VALUES = {"", "?", "nan", "none", "null"}


def scan_files(conn: sqlite3.Connection, paths: list[Path], split: str,
               label_column: str, group_columns: list[str], normal_labels: set[str],
               limit: int, common_features: tuple[str, ...] | None):
    """CSV satırlarını RAM'e yüklemeden SQLite ile denetler."""
    total = 0
    classes: Counter = Counter()
    missing: Counter = Counter()
    files = []
    columns_by_file = {}
    normal_count = 0
    missing_groups = 0
    for path in paths:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            columns = reader.fieldnames
            if not columns:
                raise ValueError(f"CSV dosyası boş/başlıksız: {path}")
            if any(c is None or not c.strip() for c in columns):
                raise ValueError(f"Boş sütun adı var: {path}")
            features = canonical_feature_columns(columns, label_column)
            missing_group_cols = sorted(set(group_columns) - set(columns))
            if missing_group_cols:
                raise ValueError(f"{path}: Grup sütunları eksik: {missing_group_cols}")
            if common_features is None:
                common_features = tuple(features)
            elif tuple(features) != common_features:
                only_here = sorted(set(features) - set(common_features))
                missing_here = sorted(set(common_features) - set(features))
                raise ValueError(
                    f"Veri şeması uyuşmazlığı: {path}. Sadece bu dosyada: {only_here}; "
                    f"eksik: {missing_here}. Ortak şema olmadan hash karşılaştırılamaz."
                )
            columns_by_file[str(path)] = columns
            rows_read = 0
            batch = []
            for row in reader:
                if None in row:
                    raise ValueError(f"CSV'de başlıktan fazla alan var: {path}, satır {reader.line_num}")
                if any(value is None for value in row.values()):
                    raise ValueError(f"CSV'de eksik alan sayısı var: {path}, satır {reader.line_num}")
                label = row[label_column].strip()
                if not label:
                    raise ValueError(f"Boş etiket: {path}, satır {reader.line_num}")
                row_hash = normalized_row_hash(row, features)
                group = group_identifier(row, group_columns)
                if group_columns and group is None:
                    missing_groups += 1
                classes[label] += 1
                if label.casefold() in normal_labels:
                    normal_count += 1
                for column, value in row.items():
                    if value.strip().casefold() in MISSING_VALUES:
                        missing[column] += 1
                batch.append((row_hash, split, label, group))
                rows_read += 1
                total += 1
                if len(batch) == BATCH_SIZE:
                    conn.executemany(
                        "INSERT INTO records (row_hash, split, label, group_id) VALUES (?, ?, ?, ?)", batch)
                    batch.clear()
                if limit and rows_read >= limit:
                    break
            if batch:
                conn.executemany(
                    "INSERT INTO records (row_hash, split, label, group_id) VALUES (?, ?, ?, ?)", batch)
            conn.commit()
        files.append({
            "file": str(path), "size_bytes": path.stat().st_size,
            "sha256": sha256_file(path), "rows_read": rows_read,
            "sample_row_limit_per_file": limit or None,
        })
    return ({
        "rows": total, "normal_rows": normal_count if normal_labels else None,
        "class_distribution": dict(sorted(classes.items())),
        "missing_cells_by_column": dict(sorted(missing.items())),
        "missing_group_id_rows": missing_groups if group_columns else None,
        "columns_by_file": columns_by_file, "files": files,
    }, common_features)


def summarize(conn: sqlite3.Connection, groups_requested: bool) -> dict:
    """Bölme içi ve bölmeler arası çakışmalar benzersiz hash bazında ölçülür."""
    conn.execute("CREATE INDEX ix_records_hash ON records (row_hash)")
    conn.execute("CREATE INDEX ix_records_group ON records (group_id)")
    queries = {
        "cross_split_distinct_duplicate_feature_rows": """
            SELECT COUNT(*) FROM (
              SELECT row_hash FROM records GROUP BY row_hash
              HAVING COUNT(DISTINCT split)>1
            )""",
        "train_duplicate_feature_rows_excess": """
            SELECT COALESCE(SUM(n-1),0) FROM (
              SELECT COUNT(*) AS n FROM records WHERE split='train'
              GROUP BY row_hash HAVING n>1
            )""",
        "test_duplicate_feature_rows_excess": """
            SELECT COALESCE(SUM(n-1),0) FROM (
              SELECT COUNT(*) AS n FROM records WHERE split='test'
              GROUP BY row_hash HAVING n>1
            )""",
        "distinct_feature_hashes_with_conflicting_labels": """
            SELECT COUNT(*) FROM (
              SELECT row_hash FROM records GROUP BY row_hash
              HAVING COUNT(DISTINCT label)>1
            )""",
    }
    result = {name: conn.execute(sql).fetchone()[0] for name, sql in queries.items()}
    result["cross_split_distinct_group_overlap"] = (
        conn.execute("""SELECT COUNT(*) FROM (
          SELECT group_id FROM records WHERE group_id IS NOT NULL
          GROUP BY group_id HAVING COUNT(DISTINCT split)>1
        )""").fetchone()[0]
        if groups_requested else None
    )
    return result


def make_markdown(report: dict) -> str:
    a, b = report["train"], report["test"]
    normal_note = (
        f"{a['normal_rows']} / {b['normal_rows']}"
        if report["normal_labels"] else "Normal etiketleri belirtilmedi; ölçülmedi"
    )
    lines = [
        "# Veri kartı – betik tarafından üretilen denetim",
        "", f"- Durum: **{report['status']}**",
        f"- Eğitim/test satırları: **{a['rows']} / {b['rows']}**",
        f"- Normal satırlar (eğitim/test): **{normal_note}**",
        f"- Normal kabul edilen etiketler: `{report['normal_labels']}`",
        f"- Eğitim sınıfları: `{a['class_distribution']}`",
        f"- Test sınıfları: `{b['class_distribution']}`",
        f"- İki bölmede ortak BENZERSİZ özellik satırı hash'i: **{report['cross_split_distinct_duplicate_feature_rows']}**",
        f"- Eğitim bölmesindeki ek tekrar sayısı: **{report['train_duplicate_feature_rows_excess']}**",
        f"- Test bölmesindeki ek tekrar sayısı: **{report['test_duplicate_feature_rows_excess']}**",
        f"- Çelişkili etiketli benzersiz özellik hash'i: **{report['distinct_feature_hashes_with_conflicting_labels']}**",
        f"- Ortak grup sayısı: **{report['cross_split_distinct_group_overlap']}**",
        f"- Şüpheli isim taşıyan sütunlar: `{report['possible_leakage_column_names']}`",
        "", "## Kaynak dosyaları", "",
        "| Bölme | CSV | SHA-256 | İncelenen satır |", "|---|---|---|---:|",
    ]
    for split in ("train", "test"):
        for item in report[split]["files"]:
            lines.append(f"| {split} | `{Path(item['file']).name}` | `{item['sha256']}` | {item['rows_read']} |")
    lines.extend([
        "", "## Yorum sınırları", "",
        "- Ortak hash, ham değerleri aynı olan özellik satırını gösterir; tek başına sahte korelasyonun tümünü kanıtlamaz.",
        "- Kimlik/oturum sızıntısı yalnız sütun adı taramasıyla dışlanamaz. MAC/IP ve dolaylı vekiller ayrıca incelenmelidir.",
        "- Grup alanı girilmediyse oturum/cihaz çakışması **test edilmedi**.",
        "- `--max-rows` kullanılmışsa rapor **kısmi örneklem denetimidir**, tam veri raporu değildir.",
        "- Bu betik herhangi bir train/validation bölmesi veya makine öğrenmesi eğitimi yapmaz.",
        "",
    ])
    return "\n".join(lines)


def run(train_dir: Path, test_dir: Path, label_column: str,
        group_columns: list[str], output_dir: Path, max_rows: int = 0,
        normal_labels: list[str] | None = None) -> dict:
    if max_rows < 0:
        raise ValueError("--max-rows negatif olamaz")
    train_dir = Path(train_dir)
    test_dir = Path(test_dir)
    output_dir = Path(output_dir)
    if train_dir.resolve() == test_dir.resolve():
        raise ValueError("Eğitim ve test klasörü aynı olamaz")
    train, test = find_csv_files(train_dir), find_csv_files(test_dir)
    if not train or not test:
        raise ValueError("Eğitim ve test klasörlerinin ikisinde de en az bir CSV bulunmalı")
    output_dir.mkdir(parents=True, exist_ok=True)
    db_path = output_dir / "_audit_temp.sqlite"
    if db_path.exists():
        raise FileExistsError(f"Önceki çalışma dosyası mevcut; inceleyin ve kaldırın: {db_path}")
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE records (row_hash TEXT NOT NULL, split TEXT NOT NULL, "
                 "label TEXT NOT NULL, group_id TEXT)")
    normal_set = {x.casefold() for x in (normal_labels or [])}
    try:
        a, schema = scan_files(conn, train, "train", label_column, group_columns,
                               normal_set, max_rows, None)
        b, schema = scan_files(conn, test, "test", label_column, group_columns,
                               normal_set, max_rows, schema)
        aggregates = summarize(conn, bool(group_columns))
        report = {
            "status": "partial_sample_only" if max_rows else "full_csv_row_audit",
            "dataset_warning": "Bu yalnızca CSV kaydı/sütun denetimidir; bilimsel sızıntı analizi tamamlanmış değildir.",
            "label_column": label_column,
            "normal_labels": normal_labels or [],
            "group_columns": group_columns,
            "schema_feature_columns": list(schema),
            "train": a, "test": b,
            **aggregates,
            "possible_leakage_column_names": suspect_columns([*schema, label_column]),
            "warnings": [],
        }
        if not group_columns:
            report["warnings"].append("Grup sütunu verilmedi; oturum/cihaz çakışması bilinmiyor.")
        if not normal_set:
            report["warnings"].append("Normal etiket tanımlanmadı; normal satır sayısı bilinmiyor.")
        if max_rows:
            report["warnings"].append("Dosya başına satır sınırı var; tam veri denetimi değildir.")
        if aggregates["cross_split_distinct_duplicate_feature_rows"]:
            report["warnings"].append("Eğitim/test arasında birebir aynı özellik satırları bulundu!")
        if aggregates["cross_split_distinct_group_overlap"]:
            report["warnings"].append("Eğitim/test arasında ortak grup kimlikleri bulundu!")
        (output_dir / "audit.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        (output_dir / "veri_karti.md").write_text(make_markdown(report), encoding="utf-8")
        return report
    finally:
        conn.close()
        # Bu geçici SQLite dosyası ham kimlik değerleri tutabilir, pakete alınmamalı.
        try:
            db_path.unlink()
        except FileNotFoundError:
            pass


def main() -> None:
    # Gerçek kaynaklar ayrı şema/etiket sözleşmesine sahiptir; demo API'si korunur.
    if "--real-data" in sys.argv:
        from src.real_data_audit import main as real_main
        real_main(sys.argv[1:])
        return
    parser = argparse.ArgumentParser(
        description="CSV veri kartı, SHA-256, etiket, tekrar ve bölme çakışması denetimi")
    parser.add_argument("--train-dir", type=Path, required=True)
    parser.add_argument("--test-dir", type=Path, required=True)
    parser.add_argument("--label-column", required=True,
                        help="Gerçek CSV etiket sütununun büyük/küçük harfe duyarlı adı")
    parser.add_argument("--normal-label", action="append", dest="normal_labels", default=[],
                        help="Normal sınıf adı; birden çok kez yazılabilir")
    parser.add_argument("--group-columns", nargs="*", default=[],
                        help="Varsa cihaz/oturum grup sütunları")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--max-rows", type=int, default=0,
                        help="Dosya başına sınır; 0=dosyanın tamamı")
    args = parser.parse_args()
    try:
        out = run(**vars(args))
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(2, f"Veri denetimi hatası: {exc}\n")
    print(json.dumps({
        "status": out["status"],
        "train_rows": out["train"]["rows"],
        "test_rows": out["test"]["rows"],
        "cross_split_duplicates": out["cross_split_distinct_duplicate_feature_rows"],
        "cross_split_groups": out["cross_split_distinct_group_overlap"],
        "warnings": out["warnings"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
