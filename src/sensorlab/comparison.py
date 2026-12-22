import pandas as pd


def common_numeric_columns(
    data1: pd.DataFrame,
    data2: pd.DataFrame,
) -> list[str]:
    """获取两组实验数据中共同的数值列。"""

    columns1 = data1.select_dtypes(
        include="number"
    ).columns

    columns2 = data2.select_dtypes(
        include="number"
    ).columns

    return [
        column for column in columns1
        if column in columns2
    ]


def compare_column(
    data1: pd.DataFrame,
    data2: pd.DataFrame,
    column: str,
) -> pd.DataFrame:
    """比较两组实验数据的统计指标。"""

    if column not in common_numeric_columns(data1, data2):
        raise ValueError("两组数据中没有相同的数值列。")

    a = data1[column]
    b = data2[column]

    result = pd.DataFrame(
        {
            "实验A": [
                a.count(),
                a.mean(),
                a.std(),
                a.min(),
                a.max(),
            ],
            "实验B": [
                b.count(),
                b.mean(),
                b.std(),
                b.min(),
                b.max(),
            ],
        },
        index=[
            "样本数",
            "平均值",
            "标准差",
            "最小值",
            "最大值",
        ],
    )

    result["差值(B-A)"] = (
        result["实验B"] - result["实验A"]
    )

    return result.round(4)