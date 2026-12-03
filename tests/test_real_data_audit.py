import csv
import hashlib
import json
from collections import Counter

import pytest

from src.real_data_audit import audit_ciciomt, audit_wustl, load_manifest, overlap, render_reports


def cic_fixture(tmp_path):
    records = []
    definitions = [
        ('train', 'Benign', ['1', '1', '1.0']),
        ('train', 'Recon-Port_Scan', ['2', '2', '3']),
        ('test', 'Benign', ['1', '4']),
        ('test', 'Recon-Port_Scan', ['2', '2', '2', '5']),
    ]
    for split, family, values in definitions:
        name = f'{family}_{split}.pcap.csv'
        directory = tmp_path/split
        directory.mkdir(exist_ok=True)
        header = ','.join(f'f{i}' for i in range(45))
        lines = [','.join([v]*45) for v in values]
        (directory/name).write_text(header+'\n'+'\n'.join(lines)+'\n', encoding='utf-8')
        records.append({'split': split, 'filename': name, 'family': family,
                        'label': 0 if family == 'Benign' else 1})
    return records


def test_ciciomt_full_scan_counts_multiplicities_and_text_not_numeric(tmp_path):
    manifest = cic_fixture(tmp_path)
    r = audit_ciciomt(tmp_path, manifest)
    assert r['train']['rows'] == 6
    assert r['train']['normal_rows'] == 3
    assert r['train']['unique_feature_rows'] == 4  # 1 != 1.0
    assert r['train']['duplicate_feature_rows_excess'] == 2
    assert r['overlap'] == {'shared_unique_feature_rows': 2,
                            'train_records_in_overlap': 4, 'test_records_in_overlap': 4}
    assert r['binary_conflicting_feature_hashes'] == 0
    for f in r['files']:
        assert f['sha256'] == hashlib.sha256((tmp_path/f['split']/f['filename']).read_bytes()).hexdigest()
    assert str(tmp_path) not in json.dumps(r)
    assert r['device_session_overlap'] is None


def test_ciciomt_binary_conflict(tmp_path):
    manifest = cic_fixture(tmp_path)
    p = tmp_path/'test/Recon-Port_Scan_test.pcap.csv'
    with p.open('a') as f:
        f.write(','.join(['1']*45)+'\n')
    assert audit_ciciomt(tmp_path, manifest)['binary_conflicting_feature_hashes'] == 1


@pytest.mark.parametrize('problem', ['missing', 'extra', 'schema', 'malformed'])
def test_ciciomt_fails_closed(tmp_path, problem):
    manifest = cic_fixture(tmp_path)
    p = tmp_path/'test/Benign_test.pcap.csv'
    if problem == 'missing':
        p.unlink()
    elif problem == 'extra':
        (tmp_path/'surprise.csv').write_text('x\n1\n')
    elif problem == 'schema':
        p.write_text(p.read_text().replace('f0,', 'other,'))
    else:
        with p.open('a') as f:
            f.write('broken,row\n')
    with pytest.raises(ValueError):
        audit_ciciomt(tmp_path, manifest)


@pytest.mark.parametrize('change', ['duplicate', 'traversal', 'label', 'family'])
def test_invalid_label_manifest(tmp_path, change):
    records = cic_fixture(tmp_path)
    if change == 'duplicate': records.append(records[0])
    if change == 'traversal': records[0]['filename'] = '../Benign_train.pcap.csv'
    if change == 'label': records[0]['label'] = 1
    if change == 'family': records[0]['family'] = 'Unexpected'
    p = tmp_path/'manifest.json'
    p.write_text(json.dumps({'files': records}))
    with pytest.raises(ValueError): load_manifest(p)


def wustl_fixture(tmp_path, mixed=False):
    p = tmp_path/'wustl.csv'
    with p.open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['x', 'SrcMac', 'SrcAddr', 'Label', 'Attack Category'])
        writer.writerows([['1', 'secret-a', 'private-ip', '0', 'normal'],
                         ['2', 'secret-b', 'private-ip', '1', 'Spoofing'],
                         ['2', 'secret-b', 'private-ip', '1', 'Data Alteration']])
        if mixed:
            writer.writerow(['1', 'secret-a', 'private-ip', '1', 'Spoofing'])
    return p


def test_wustl_excludes_both_targets_and_redacts_identifiers(tmp_path):
    r = audit_wustl(wustl_fixture(tmp_path))
    assert r['rows'] == 3
    assert r['exact_duplicate_rows_excess'] == 0
    assert r['feature_duplicate_rows_excess'] == 1
    assert r['class_distribution'] == {'0': 1, '1': 2}
    assert r['feature_columns'] == ['x', 'SrcMac', 'SrcAddr']
    assert r['srcmac_label_relationship']['values_in_both_binary_classes'] == 0
    assert r['train_test_overlap'] is None
    for secret in ['secret-a', 'secret-b', 'private-ip', str(tmp_path)]:
        assert secret not in json.dumps(r)


def test_wustl_detects_mixed_mac_and_conflicting_features(tmp_path):
    r = audit_wustl(wustl_fixture(tmp_path, mixed=True))
    assert r['conflicting_feature_vectors'] == 1
    assert r['srcmac_label_relationship']['values_with_multiple_labels'] == 1
    assert not r['srcmac_label_relationship']['each_value_has_single_label']


@pytest.mark.parametrize('content', ['x,Label,SrcMac\n1,0,a\n',
                                     'x,Label,Attack Category,SrcMac\n1,2,unknown,a\n',
                                     'x,Label,Attack Category,SrcMac\n1,0,normal\n'])
def test_wustl_invalid_schema_or_row(tmp_path, content):
    p = tmp_path/'bad.csv'
    p.write_text(content)
    with pytest.raises(ValueError): audit_wustl(p)


def test_disjoint_overlap_is_zero():
    assert overlap(Counter(a=2), Counter(b=3)) == {
        'shared_unique_feature_rows': 0, 'train_records_in_overlap': 0, 'test_records_in_overlap': 0}


def test_reports_derive_numbers_and_provenance_from_inputs(tmp_path):
    manifest = cic_fixture(tmp_path)
    c = audit_ciciomt(tmp_path, manifest)
    w = audit_wustl(wustl_fixture(tmp_path))
    card, collisions = render_reports({'ciciomt': c, 'wustl': w, 'provenance': {'code_commit': 'abc123'}})
    assert 'abc123' in card and 'abc123' in collisions
    assert 'Toplam **12**' in card
    assert '| Ortak benzersiz özellik hash\'i | 2 |' in collisions
    assert '357' not in collisions
    assert 'secret-a' not in card+collisions
