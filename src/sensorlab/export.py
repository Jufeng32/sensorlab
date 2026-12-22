import pandas as pd

from sensorlab.statistics import describe_numeric


def export_csv(
    data: pd.DataFrame,
    include_index: bool = False,
) -> bytes:
    """将数据转换为CSV文件内容。"""

    return data.to_csv(
        index=include_index
    ).encode("utf-8-sig")


def generate_report(
    original: pd.DataFrame,
    cleaned: pd.DataFrame,
) -> str:
    """生成实验数据分析报告。"""

    statistics = describe_numeric(cleaned)
    fence = "```"

    return f"""# SensorLab 实验数据分析报告

## 1. 数据基本信息

- 原始数据行数：{len(original)}
- 原始数据列数：{len(original.columns)}
- 原始缺失值数量：{original.isna().sum().sum()}

## 2. 数据清洗结果

- 清洗后行数：{len(cleaned)}
- 清洗后列数：{len(cleaned.columns)}
- 减少的行数：{len(original) - len(cleaned)}
- 剩余缺失值：{cleaned.isna().sum().sum()}

## 3. 描述性统计分析

{fence}csv
{statistics.to_csv()}
{fence}

本报告由 SensorLab 根据当前数据自动生成。
"""