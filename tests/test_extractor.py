import json

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from src.extractor import COLUMNS, extract_json, filter_rows, load_data


@pytest.fixture
def sample_df():
    """抽出条件テストで共有する4行のサンプルDataFrameを作成します。"""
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
    """各比較演算子が期待する値の行だけを抽出することを確認します。"""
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
    """両端指定と片側指定の範囲条件が正しく適用されることを確認します。"""
    result = filter_rows(sample_df, {"value": condition})

    assert result["value"].tolist() == expected


def test_filter_rows_rejects_range_on_string_column():
    """文字列列に範囲条件を指定すると明示的なValueErrorになることを確認します。"""
    df = pd.DataFrame({"species": ["Iris-setosa", "Iris-versicolor"]})

    with pytest.raises(ValueError, match="文字列列では範囲指定できません"):
        filter_rows(df, {"species": (1, 5)})


def test_filter_rows_rejects_order_comparison_on_string_column(sample_df):
    """文字列列への大小比較が明示的なValueErrorになることを確認します。"""
    with pytest.raises(ValueError, match="文字列列では比較演算子を使えません"):
        filter_rows(sample_df, [{"column": "group", "operator": ">", "value": "a"}])


def test_filter_rows_combines_conditions_with_and(sample_df):
    """複数列の条件がANDとして適用されることを確認します。"""
    result = filter_rows(sample_df, {
        "value": (">=", 3),
        "group": "b",
    })

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_rejects_unknown_column(sample_df):
    """存在しない列名の条件を指定するとKeyErrorになることを確認します。"""
    with pytest.raises(KeyError, match="missing"):
        filter_rows(sample_df, {"missing": 1})


def test_filter_rows_rejects_unknown_operator(sample_df):
    """未対応の演算子を指定するとValueErrorになることを確認します。"""
    with pytest.raises(ValueError, match="~="):
        filter_rows(sample_df, {"value": ("~=", 3)})


def test_filter_rows_exact_match_with_single_value(sample_df):
    """単一値の完全一致条件が正しく抽出されることを確認します。"""
    result = filter_rows(sample_df, {"group": "a"})

    assert result["value"].tolist() == [1, 3]


def test_filter_rows_without_conditions_returns_all_rows(sample_df):
    """条件が空の場合に全行が返されることを確認します。"""
    result = filter_rows(sample_df, {})

    assert_frame_equal(result, sample_df)


def test_filter_rows_with_no_matches_returns_empty_dataframe(sample_df):
    """一致する行がない場合に列構造を保った空DataFrameを返すことを確認します。"""
    result = filter_rows(sample_df, {"value": 99})

    assert result.empty
    assert result.columns.tolist() == sample_df.columns.tolist()


def test_filter_rows_does_not_modify_original_dataframe(sample_df):
    """抽出処理が入力DataFrameを変更しないことを確認します。"""
    original = sample_df.copy(deep=True)

    filter_rows(sample_df, {"value": (">=", 3)})

    assert_frame_equal(sample_df, original)


def test_filter_rows_double_equals_matches_single_equals(sample_df):
    """==演算子が=演算子と同じ結果になることを確認します。"""
    single_equals = filter_rows(sample_df, {"value": ("=", 3)})
    double_equals = filter_rows(sample_df, {"value": ("==", 3)})

    assert_frame_equal(double_equals, single_equals)


def test_filter_rows_accepts_json_decoded_conditions(sample_df):
    """JSONから復元したリスト形式の条件を処理できることを確認します。"""
    conditions = json.loads('{"value": [">=", 3], "group": "b"}')

    result = filter_rows(sample_df, conditions)

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_accepts_condition_list(sample_df):
    """列・演算子・値を持つ条件リストをANDで適用できることを確認します。"""
    result = filter_rows(sample_df, [
        {"column": "value", "operator": ">=", "value": 3},
        {"column": "group", "operator": "=", "value": "b"},
    ])

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_combines_multiple_conditions_on_same_column(sample_df):
    """同じ列への下限・上限条件がANDで適用されることを確認します。"""
    result = filter_rows(sample_df, [
        {"column": "value", "operator": ">=", "value": 3},
        {"column": "value", "operator": "<=", "value": 5},
    ])

    assert result["value"].tolist() == [3, 5]


def test_filter_rows_accepts_json_string_conditions(sample_df):
    """JSON文字列の条件リストを直接読み取り、抽出できることを確認します。"""
    conditions = json.dumps([
        {"column": "value", "operator": ">=", "value": 5},
        {"column": "group", "operator": "=", "value": "b"},
    ])

    result = filter_rows(sample_df, conditions)

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_converts_numeric_string(sample_df):
    """数値列の条件値として渡された数値文字列を数値に変換することを確認します。"""
    result = filter_rows(sample_df, [
        {"column": "value", "operator": ">=", "value": "5"},
    ])

    assert result["value"].tolist() == [5, 7]


def test_filter_rows_rejects_non_numeric_string_for_numeric_column(sample_df):
    """数値列に数値でない文字列を指定するとValueErrorになることを確認します。"""
    with pytest.raises(ValueError, match="数値を指定してください"):
        filter_rows(sample_df, [
            {"column": "value", "operator": ">=", "value": "not-a-number"},
        ])


def test_load_data_reads_headerless_csv():
    """ヘッダーなしCSVの全行に所定の列名を割り当てて読み込むことを確認します。"""
    df = load_data("5.1,3.5,1.4,0.2,Iris-setosa\n4.9,3.0,1.4,0.2,Iris-setosa")

    assert df.columns.tolist() == COLUMNS
    assert df.shape == (2, 5)
    assert df.iloc[0]["sepal_length"] == 5.1


def test_extract_json_returns_filtered_rows_and_csv(sample_df):
    """抽出結果をJavaScript向けJSONとCSV文字列に変換できることを確認します。"""
    result = json.loads(extract_json(
        sample_df,
        json.dumps([{"column": "value", "operator": ">=", "value": "5"}]),
        json.dumps(["group", "value"]),
    ))

    assert result["count"] == 2
    assert result["total"] == 4
    assert result["columns"] == ["group", "value"]
    assert result["rows"] == [
        {"group": "b", "value": "5"},
        {"group": "b", "value": "7"},
    ]
    assert result["csv"] == "group,value\nb,5\nb,7\n"


def test_extract_json_requires_output_columns(sample_df):
    """出力対象列が空の場合にValueErrorになることを確認します。"""
    with pytest.raises(ValueError, match="出力対象列を1つ以上"):
        extract_json(sample_df, "[]", "[]")


def test_extract_json_rejects_unknown_output_column(sample_df):
    """存在しない出力対象列を指定するとKeyErrorになることを確認します。"""
    with pytest.raises(KeyError, match="missing"):
        extract_json(sample_df, "[]", '["missing"]')


def test_extract_json_returns_empty_csv_when_no_rows_match(sample_df):
    """抽出結果が0件でもJSONとヘッダーだけのCSVを返すことを確認します。"""
    result = json.loads(extract_json(
        sample_df,
        '[{"column":"value","operator":">","value":"99"}]',
        '["group","value"]',
    ))

    assert result["count"] == 0
    assert result["total"] == 4
    assert result["rows"] == []
    assert result["csv"] == "group,value\n"
