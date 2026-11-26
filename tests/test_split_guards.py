import pytest

from src.split_guards import (
    assert_no_cross_split_overlap, safe_model_feature_columns,
    verify_split_separation,
)


def test_no_overlap_of_three_splits():
    r = verify_split_separation({
        'train': [{'x': '1', 'session_id': 'A'}],
        'validation': [{'x': '2', 'session_id': 'B'}],
        'test': [{'x': '3', 'session_id': 'C'}],
    }, ['x'], ['session_id'])
    assert len(r) == 3
    assert_no_cross_split_overlap(r)


def test_validation_cannot_share_train_feature_row():
    r = verify_split_separation({
        'train': [{'x': '1', 'session_id': 'A'}],
        'validation': [{'x': '1', 'session_id': 'B'}],
        'test': [{'x': '3', 'session_id': 'C'}],
    }, ['x'], ['session_id'])
    assert r['train__validation']['shared_feature_rows'] == 1
    with pytest.raises(ValueError, match='çakışması'):
        assert_no_cross_split_overlap(r)


def test_test_cannot_share_validation_session():
    r = verify_split_separation({
        'train': [{'x': '1', 'session_id': 'A'}],
        'validation': [{'x': '2', 'session_id': 'B'}],
        'test': [{'x': '3', 'session_id': 'B'}],
    }, ['x'], ['session_id'])
    assert r['validation__test']['shared_groups'] == 1
    with pytest.raises(ValueError, match='çakışması'):
        assert_no_cross_split_overlap(r)


def test_main_condition_excludes_label_and_leakage_columns():
    cols = safe_model_feature_columns(['duration', 'source_mac', 'label'], 'label', ['source_mac'])
    assert cols == ['duration']


def test_main_condition_rejects_suspect_column():
    with pytest.raises(ValueError, match='şüpheli sütun'):
        safe_model_feature_columns(['duration', 'session_id', 'label'], 'label', [])


def test_control_condition_explicitly_allows_risky_column():
    cols = safe_model_feature_columns(['duration', 'session_id', 'label'], 'label', [],
                                      allow_suspected=True)
    assert 'session_id' in cols


def test_reject_missing_feature_and_missing_label():
    with pytest.raises(ValueError, match='Etiket sütunu'):
        safe_model_feature_columns(['duration'], 'label', [])
    with pytest.raises(ValueError, match='eksik sütun'):
        verify_split_separation({'train': [{'duration': '1'}], 'test': [{}]},
                                ['duration'])
