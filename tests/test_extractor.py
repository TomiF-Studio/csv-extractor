import json

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.extractor import filter_rows


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "value": [1, 3, 5, 7],
        "group": ["a", "a", "b", "b"],
    })


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        (("=", 3), [3]),
        (("!=", 3), [1, 5, 7]),
        ((">", 3), [5, 7]),
        ((">=", 3), [3, 5, 7]),
        (("<", 5), [1, 3]),
        (("<=", 5), [1, 3, 5]),
    ],
)
def test_filter_rows_comparison_operators(sample_df, condition, expected):
    result = filter_rows(sample_df, {"value": condition})

    assert result["value"].tolist() == expected


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        ((3, 5), [3, 5]),
        ((None, 3), [1, 3]),
        ((5, None), [5, 7]),
    ],
)
def test_filter_rows_ranges(sample_df, condition, expected):
    result = filter_rows(sample_df, {"value": condition})

    assert result["value"].tolist() == expected


def test_filter_rows_combines_conditions_with_and(sample_df):
    result = filter_rows(sample_df, {
        "value": (">=", 3),
        "group": "b",
    })

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_rejects_unknown_column(sample_df):
    with pytest.raises(KeyError, match="missing"):
        filter_rows(sample_df, {"missing": 1})


def test_filter_rows_rejects_unknown_operator(sample_df):
    with pytest.raises(ValueError, match="~="):
        filter_rows(sample_df, {"value": ("~=", 3)})


def test_filter_rows_exact_match_with_single_value(sample_df):
    result = filter_rows(sample_df, {"group": "a"})

    assert result["value"].tolist() == [1, 3]


def test_filter_rows_without_conditions_returns_all_rows(sample_df):
    result = filter_rows(sample_df, {})

    assert_frame_equal(result, sample_df)


def test_filter_rows_with_no_matches_returns_empty_dataframe(sample_df):
    result = filter_rows(sample_df, {"value": 99})

    assert result.empty
    assert result.columns.tolist() == sample_df.columns.tolist()


def test_filter_rows_does_not_modify_original_dataframe(sample_df):
    original = sample_df.copy(deep=True)

    filter_rows(sample_df, {"value": (">=", 3)})

    assert_frame_equal(sample_df, original)


def test_filter_rows_double_equals_matches_single_equals(sample_df):
    single_equals = filter_rows(sample_df, {"value": ("=", 3)})
    double_equals = filter_rows(sample_df, {"value": ("==", 3)})

    assert_frame_equal(double_equals, single_equals)


def test_filter_rows_accepts_json_decoded_conditions(sample_df):
    conditions = json.loads('{"value": [">=", 3], "group": "b"}')

    result = filter_rows(sample_df, conditions)

    assert result["value"].tolist() == [5, 7]
