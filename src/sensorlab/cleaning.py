import pandas as pd


def clean_data(
    data: pd.DataFrame,
    remove_duplicates: bool = True,
    missing_method: str = "keep",
) -> pd.DataFrame:
    """对实验数据进行清洗。"""

    result = data.copy()

    if remove_duplicates:
        result = result.drop_duplicates()

    if missing_method == "drop":
        result = result.dropna()

    elif missing_method in ("mean", "median"):
        numeric_columns = result.select_dtypes(
            include="number"
        ).columns

        numeric_data = result[numeric_columns]

        if missing_method == "mean":
            values = numeric_data.mean()
        else:
            values = numeric_data.median()

        result[numeric_columns] = numeric_data.fillna(values)

    elif missing_method != "keep":
        raise ValueError("不支持的缺失值处理方法。")

    return result.reset_index(drop=True)