import csv
import importlib.util
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / '01_veri_denetimi.py'
spec = importlib.util.spec_from_file_location('audit_script', SCRIPT)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def write_csv(where, name, cols, rows):
    where.mkdir(parents=True, exist_ok=True)
    with (where / name).open('w', encoding='utf-8-sig', newline='') as handle:
        wr = csv.writer(handle)
        wr.writerow(cols)
        wr.writerows(rows)


def test_detects_exact_duplicates_even_if_column_order_changes(tmp_path):
    tr, te = tmp_path / 'train', tmp_path / 'test'
    write_csv(tr, 'a.csv', ['flow', 'label', 'device_id'],
              [(1, 'Benign', 'A'), (2, 'Attack', 'B'), (2, 'Attack', 'B')])
    write_csv(te, 'b.csv', ['device_id', 'flow', 'label'],
              [('A', 1, 'Benign'), ('C', 3, 'Attack')])
    report = audit.run(tr, te, 'label', ['device_id'], tmp_path / 'out',
                       normal_labels=['Benign'])
    assert report['cross_split_distinct_duplicate_feature_rows'] == 1
    assert report['cross_split_distinct_group_overlap'] == 1
    assert report['train_duplicate_feature_rows_excess'] == 1
    assert report['train']['normal_rows'] == 1
    assert report['test']['normal_rows'] == 1
    assert len(report['train']['files'][0]['sha256']) == 64
    assert (tmp_path / 'out' / 'veri_karti.md').is_file()
    assert not (tmp_path / 'out' / '_audit_temp.sqlite').exists()


def test_rejects_incompatible_schema(tmp_path):
    tr, te = tmp_path / 'train', tmp_path / 'test'
    write_csv(tr, 'a.csv', ['flow', 'label'], [(1, 0)])
    write_csv(te, 'b.csv', ['extra', 'label'], [(3, 1)])
    with pytest.raises(ValueError, match='şeması uyuşmazlığı'):
        audit.run(tr, te, 'label', [], tmp_path / 'out')
    assert not (tmp_path / 'out' / '_audit_temp.sqlite').exists()


def test_rejects_duplicate_header(tmp_path):
    tr, te = tmp_path / 'train', tmp_path / 'test'
    write_csv(tr, 'a.csv', ['flow', 'flow', 'label'], [(1, 1, 0)])
    write_csv(te, 'b.csv', ['flow', 'label'], [(1, 0)])
    with pytest.raises(ValueError, match='Yinelenen'):
        audit.run(tr, te, 'label', [], tmp_path / 'out')


def test_conflicting_labels_for_same_feature_hash(tmp_path):
    tr, te = tmp_path / 'train', tmp_path / 'test'
    write_csv(tr, 'a.csv', ['flow', 'label'], [(1, 0)])
    write_csv(te, 'b.csv', ['flow', 'label'], [(1, 1)])
    report = audit.run(tr, te, 'label', [], tmp_path / 'out')
    assert report['distinct_feature_hashes_with_conflicting_labels'] == 1
    assert report['cross_split_distinct_duplicate_feature_rows'] == 1
    assert report['cross_split_distinct_group_overlap'] is None


def test_sample_is_marked_partial(tmp_path):
    tr, te = tmp_path / 'train', tmp_path / 'test'
    write_csv(tr, 'a.csv', ['flow', 'label'], [(1, 0), (2, 1)])
    write_csv(te, 'b.csv', ['flow', 'label'], [(3, 0), (4, 1)])
    report = audit.run(tr, te, 'label', [], tmp_path / 'out', max_rows=1)
    assert report['status'] == 'partial_sample_only'
    assert report['train']['rows'] == 1
    assert report['test']['rows'] == 1
    assert any('tam veri denetimi değildir' in warning for warning in report['warnings'])


def test_cannot_use_same_train_and_test_directory(tmp_path):
    folder = tmp_path / 'a'
    write_csv(folder, 'a.csv', ['x', 'label'], [(1, 0)])
    with pytest.raises(ValueError, match='aynı olamaz'):
        audit.run(folder, folder, 'label', [], tmp_path / 'out')
