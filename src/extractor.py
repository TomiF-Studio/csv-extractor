import io
import json
import operator
from pathlib import Path

import pandas as pd

COLUMNS = [
    "sepal_length",
    "sepal_width",
    "petal_length",
    "petal_width",
    "species",
]
NUMERIC_COLUMNS = COLUMNS[:-1]

OPERATORS = {
    "=": operator.eq,
    "==": operator.eq,
    "!=": operator.ne,
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
}


def load_data(csv_text):
    """CSV文字列を列名付きのDataFrameとして読み込みます。"""
    return pd.read_csv(io.StringIO(csv_text), header=None, names=COLUMNS)


def _apply_condition(df, column, value, comparison=None):
    """DataFrameに単一値の比較または数値範囲の条件を適用します。"""
    if column not in df.columns:
        raise KeyError(f"列が見つかりません: {column}")

    if comparison is None and isinstance(value, (tuple, list)) and len(value) == 2:
        # 両端指定の範囲条件を適応
        first, second = value
        if isinstance(first, str):
            # 文字列の場合比較演算子と条件値を取得
            comparison, value = first, second
        else:
            if not pd.api.types.is_numeric_dtype(df[column]):
                raise ValueError(f"文字列列では範囲指定できません: {column}")

            if first is not None:
                # １つ目が指定されている場合
                df = df[df[column] >= _coerce_value(df, column, first)]

            if second is not None:
                # ２つ目が指定されている場合
                df = df[df[column] <= _coerce_value(df, column, second)]

            # フィルタリングして終了
            return df

    # 単一値の比較条件を適用
    comparison = comparison or "="
    if comparison not in OPERATORS:
        # 想定外の演算子が指定された場合はエラーにする
        raise ValueError(f"未対応の演算子です: {comparison}")

    if comparison not in ("=", "==", "!=") and not pd.api.types.is_numeric_dtype(df[column]):
        # 文字列列に対して大小比較演算子を使うとエラーにする
        raise ValueError(f"文字列列では比較演算子を使えません: {column}")

    # 条件値を列の型に合わせて変換してから比較する
    value = _coerce_value(df, column, value)
    return df[OPERATORS[comparison](df[column], value)]


def _coerce_value(df, column, value):
    """列の型に合わせて条件値を変換し、数値列では数値にします。"""
    if pd.api.types.is_numeric_dtype(df[column]):
        try:
            return float(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{column}には数値を指定してください: {value}") from error
    return value


def filter_rows(df, conditions):
    """
    条件をANDで適用します。辞書形式とJSON由来の条件リストに対応します。
    """
    if isinstance(conditions, str):
        conditions = json.loads(conditions)

    if isinstance(conditions, dict):
        # 辞書形式の条件を条件リストに変換
        if {"column", "value"} <= conditions.keys():
            conditions = [conditions]
        else:
            conditions = [
                {"column": column, "value": value}
                for column, value in conditions.items()
            ]

    if not isinstance(conditions, list):
        # 想定外の条件形式が指定された場合はエラーにする
        raise TypeError("条件は辞書または条件リストで指定してください")

    # 条件リストを順に適用していく
    for condition in conditions:
        if not isinstance(condition, dict) or not {"column", "value"} <= condition.keys():
            # 想定外の条件形式が指定された場合はエラーにする
            raise ValueError("各条件にcolumnとvalueが必要です")

        df = _apply_condition(
            df,
            condition["column"],
            condition["value"],
            condition.get("operator"),
        )

    return df


def extract_json(df, conditions_json, columns_json):
    """条件抽出結果をJavaScriptで扱えるJSONに変換します。"""
    conditions = json.loads(conditions_json)
    columns = json.loads(columns_json)

    if not isinstance(columns, list) or not columns:
        # 想定外の列指定がされた場合はエラーにする
        raise ValueError("出力対象列を1つ以上選択してください")

    unknown_columns = set(columns) - set(df.columns)
    if unknown_columns:
        # 想定外の列指定がされた場合はエラーにする
        raise KeyError(f"列が見つかりません: {', '.join(sorted(unknown_columns))}")

    result = filter_rows(df, conditions)[columns]
    return json.dumps(
        {
            "columns": columns,
            "rows": json.loads(result.astype(str).to_json(orient="records")),
            "csv": result.to_csv(index=False),
            "count": len(result),
            "total": len(df),
        },
        ensure_ascii=False,
    )


def main():
    """data/iris.csvを読み込み、列名付きのDataFrameを返します。"""
    csv_path = Path(__file__).resolve().parent.parent / "data" / "iris.csv"
    return load_data(csv_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(main())
