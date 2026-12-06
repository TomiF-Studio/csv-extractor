from pathlib import Path
import pandas as pd

COLUMNS = [
    "sepal_length",
    "sepal_width",
    "petal_length",
    "petal_width",
    "species",
]

def filter_rows(df, conditions):
    """
    データフレームの行を指定された条件に基づいてフィルタリングします。

    Parameters:
        df (pd.DataFrame): 入力のデータフレーム。
        conditions (dict): キーを列名、値を条件にした辞書。
            完全一致: {"species": "Iris-setosa"}
            比較: {"sepal_length": []">=", 5]}
            範囲（両端を含む）: {"sepal_length": (5, 7)}
            片側の範囲: {"sepal_length": (None, 7)}
            複数条件はAND:
                {"sepal_length": []">=", 5], "species": "Iris-versicolor"}

    Returns:
        pd.DataFrame: 指定された条件を満たす行のみを含む新しいデータフレーム。
    """
    for column, value in conditions.items():
        if column not in df.columns:
            raise KeyError(f"列が見つかりません: {column}")

        if isinstance(value, (tuple, list)) and len(value) == 2:
            first, second = value

            if isinstance(first, str):
                operators = {
                    "=": lambda: df[column] == second,
                    "==": lambda: df[column] == second,
                    "!=": lambda: df[column] != second,
                    ">": lambda: df[column] > second,
                    ">=": lambda: df[column] >= second,
                    "<": lambda: df[column] < second,
                    "<=": lambda: df[column] <= second,
                }
                if first not in operators:
                    raise ValueError(f"未対応の演算子です: {first}")
                df = df[operators[first]()]
            else:
                if first is not None:
                    df = df[df[column] >= first]
                if second is not None:
                    df = df[df[column] <= second]
        else:
            df = df[df[column] == value]

    return df

def main():
    csv_path = Path(__file__).resolve().parent.parent / "data" / "iris.csv"
    df = pd.read_csv(csv_path, header=None, names=COLUMNS)

    df = filter_rows(df, conditions)
    df = df[columns]

    csv_data = df.to_csv(index=False)
    return df


if __name__ == "__main__":
    main()
