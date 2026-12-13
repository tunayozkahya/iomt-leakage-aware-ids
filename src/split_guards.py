"""Eğitim/doğrulama/test sızıntısı için bağımsız kontrol yardımcıları.

Bu modül bir veri bölmesi OLUŞTURMAZ ve model eğitmez. Bölme oluşturulduktan
sonra kontrol edilir. Sütun adı temelli şüphe, sızıntının ispatı değildir.
"""
from __future__ import annotations

from itertools import combinations
from typing import Mapping, Sequence

from src.audit_utils import normalized_row_hash, group_identifier, suspect_columns


def verify_split_separation(
    splits: Mapping[str, Sequence[Mapping[str, str]]],
    feature_columns: Sequence[str],
    group_columns: Sequence[str] = (),
) -> dict:
    """Verilen splitler arasında aynı özellik satırı ve aynı grup var mı?

    ``feature_columns`` etiket kolonunu içermemeli; sıra çağıranın sorumluluğunda
    ancak hash işlemi öncesinde kanonik hâle getirilir.
    """
    if not splits or len(splits) < 2:
        raise ValueError('Karşılaştırma için en az iki bölme gerekli')
    if len(set(feature_columns)) != len(feature_columns) or not feature_columns:
        raise ValueError('Tekrarsız ve boş olmayan özellik sütunu listesi gerekli')
    if set(feature_columns) & set(group_columns):
        # May be needed in real audit; groups can be columns in features, so not a hard error.
        pass
    columns = sorted(feature_columns, key=lambda name: (name.casefold(), name))
    result = {}
    sigs = {}
    groups = {}
    for split_name, rows in splits.items():
        sigs[split_name], groups[split_name] = set(), set()
        for i, row in enumerate(rows):
            missing = set(columns + list(group_columns)) - set(row)
            if missing:
                raise ValueError(f'{split_name} satır {i} eksik sütun: {sorted(missing)}')
            sigs[split_name].add(normalized_row_hash(row, columns))
            g = group_identifier(row, group_columns)
            if g is not None:
                groups[split_name].add(g)
    for left, right in combinations(splits, 2):
        result[f'{left}__{right}'] = {
            'shared_feature_rows': len(sigs[left] & sigs[right]),
            'shared_groups': len(groups[left] & groups[right]) if group_columns else None,
        }
    return result


def assert_no_cross_split_overlap(report: dict) -> None:
    bad = {pair: counts for pair, counts in report.items()
           if counts['shared_feature_rows'] > 0 or (counts['shared_groups'] or 0) > 0}
    if bad:
        raise ValueError(f'Bölmelerde veri/oturum çakışması: {bad}')


def safe_model_feature_columns(
    all_columns: Sequence[str], label_column: str,
    excluded_columns: Sequence[str], *, allow_suspected: bool = False,
) -> list[str]:
    """Ana deney için şüpheli alanlar açıkça değerlendirilmeden içeri alınamaz.

    ``allow_suspected=True`` sadece raporlanacak, ayrı tutulacak ablasyon koşulu içindir.
    Kod akışının diğer bölümlerinde listeye sonradan sütun eklenmemelidir.
    """
    if label_column not in all_columns:
        raise ValueError(f'Etiket sütunu bulunamadı: {label_column}')
    if len(all_columns) != len(set(all_columns)):
        raise ValueError('Tekrarlı sütun adları var')
    unknown = set(excluded_columns) - set(all_columns)
    if unknown:
        raise ValueError(f'Çıkarılacak ancak veride bulunmayan sütun: {sorted(unknown)}')
    selected = [c for c in all_columns if c != label_column and c not in excluded_columns]
    forbidden = {"label", "attack category", "filename", "family", "class", "target", "split", "path", "row id"}
    if any(c.strip().casefold().replace("_", " ") in forbidden for c in selected):
        raise ValueError("Target or provenance in features")
    if not allow_suspected and any(c.casefold() in {"srcaddr", "dstaddr", "packet_num"} for c in selected):
        raise ValueError("Unreviewed identifier")
    flagged = suspect_columns(selected)
    if flagged and not allow_suspected:
        raise ValueError('Ana koşulda araştırılmadan kalmış şüpheli sütunlar: ' + ', '.join(flagged))
    if not selected:
        raise ValueError('Model özellik listesi boş')
    return selected
