import pandas as pd


def describe_numeric(data: pd.DataFrame) -> pd.DataFrame:
    """计算数值型实验数据的基本统计指标。"""

    numeric_data = data.select_dtypes(include="number")

    if numeric_data.empty:
        return pd.DataFrame()

    result = numeric_data.describe().T

    result = result.rename(
        columns={
            "count": "样本数",
            "mean": "平均值",
            "std": "标准差",
            "min": "最小值",
            "25%": "第一四分位数",
            "50%": "中位数",
            "75%": "第三四分位数",
            "max": "最大值",
        }
    )

    return result.round(4)
