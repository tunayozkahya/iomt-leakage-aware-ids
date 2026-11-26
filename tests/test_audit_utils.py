import pytest

from src.audit_utils import (canonical_feature_columns, group_identifier,
                             normalized_row_hash, suspect_columns)


def test_hash_ignores_dictionary_order_given_canonical_columns():
    a = {'x': '10', 'label': '1', 'ip': 'A'}
    b = {'ip': 'A', 'x': '10', 'label': '1'}
    cols = canonical_feature_columns(list(a), 'label')
    assert cols == ['ip', 'x']
    assert normalized_row_hash(a, cols) == normalized_row_hash(b, cols)


def test_different_features_have_different_hash():
    assert normalized_row_hash({'x': '1'}, ['x']) != normalized_row_hash({'x': '2'}, ['x'])


def test_suspect_column_hints_are_warnings_only():
    assert set(suspect_columns(['Source MAC', 'IAT', 'Duration', 'Class'])) == {
        'Source MAC', 'IAT'
    }


def test_group_key_unambiguous_for_pipe_and_multiple_values():
    assert group_identifier({'a':'a|b','b':'c'}, ['a','b']) != \
           group_identifier({'a':'a','b':'b|c'}, ['a','b'])
    assert group_identifier({'a': ''}, ['a']) is None


def test_missing_label_or_duplicated_columns_are_rejected():
    with pytest.raises(ValueError):
        canonical_feature_columns(['x'], 'label')
    with pytest.raises(ValueError):
        canonical_feature_columns(['x', 'x', 'label'], 'label')
