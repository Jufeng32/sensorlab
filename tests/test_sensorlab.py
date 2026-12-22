import pandas as pd
import pytest

from sensorlab.cleaning import clean_data
from sensorlab.comparison import (
    common_numeric_columns,
    compare_column,
)
from sensorlab.data_io import load_csv
from sensorlab.export import export_csv, generate_report
from sensorlab.signal_processing import (
    detect_outliers,
    moving_average,
)
from sensorlab.statistics import describe_numeric

# CSV数据读取测试


def test_load_csv():
    content = b"Time,Temperature\n0,23.5\n1,24.1\n"

    result = load_csv(content)

    assert result.shape == (2, 2)
    assert result["Temperature"].iloc[0] == 23.5


def test_empty_csv():
    with pytest.raises(ValueError):
        load_csv(b"")


def test_header_only_csv():
    with pytest.raises(ValueError):
        load_csv(b"Time,Temperature\n")


def test_chinese_encoding():
    content = "时间,温度\n0,24\n".encode("gb18030")

    result = load_csv(content)

    assert "温度" in result.columns


# 数据清洗测试


def test_remove_duplicates():
    data = pd.DataFrame({"value": [1, 1, 2, 3]})

    result = clean_data(data)

    assert len(result) == 3


def test_fill_mean():
    data = pd.DataFrame({"value": [1, None, 3]})

    result = clean_data(data, missing_method="mean")

    assert result["value"].tolist() == [1, 2, 3]


def test_fill_median():
    data = pd.DataFrame({"value": [1, None, 3, 100]})

    result = clean_data(data, missing_method="median")

    assert result["value"].iloc[1] == 3


def test_drop_missing():
    data = pd.DataFrame({"value": [1, None, 3]})

    result = clean_data(data, missing_method="drop")

    assert len(result) == 2
    assert result.isna().sum().sum() == 0


def test_keep_original_data():
    data = pd.DataFrame({"value": [1, None, 3]})

    clean_data(data, missing_method="mean")

    assert data["value"].isna().sum() == 1


def test_invalid_cleaning_method():
    data = pd.DataFrame({"value": [1, 2]})

    with pytest.raises(ValueError):
        clean_data(data, missing_method="invalid")


# 统计分析测试


def test_statistics():
    data = pd.DataFrame({"value": [1, 2, 3]})

    result = describe_numeric(data)

    assert result.loc["value", "平均值"] == 2
    assert result.loc["value", "最小值"] == 1
    assert result.loc["value", "最大值"] == 3
    assert result.loc["value", "标准差"] == 1


def test_non_numeric_statistics():
    data = pd.DataFrame({"name": ["A", "B"]})

    result = describe_numeric(data)

    assert result.empty


# 信号处理测试


def test_moving_average():
    signal = pd.Series([2, 4, 6, 8])

    result = moving_average(signal, window=2)

    assert result.tolist() == [2, 3, 5, 7]


def test_invalid_window():
    signal = pd.Series([1, 2, 3])

    with pytest.raises(ValueError):
        moving_average(signal, window=0)


def test_detect_outliers():
    signal = pd.Series([10, 11, 12, 13, 100])

    result = detect_outliers(signal)

    assert result.sum() == 1
    assert bool(result.iloc[-1])


def test_invalid_multiplier():
    signal = pd.Series([1, 2, 3])

    with pytest.raises(ValueError):
        detect_outliers(signal, multiplier=0)


# 实验对比测试


def test_common_columns():
    a = pd.DataFrame({"value": [1, 2]})
    b = pd.DataFrame({"value": [3, 4], "other": [5, 6]})

    assert common_numeric_columns(a, b) == ["value"]


def test_compare_experiments():
    a = pd.DataFrame({"value": [1, 2, 3]})
    b = pd.DataFrame({"value": [2, 3, 4]})

    result = compare_column(a, b, "value")

    assert result.loc["平均值", "实验A"] == 2
    assert result.loc["平均值", "实验B"] == 3
    assert result.loc["平均值", "差值(B-A)"] == 1


def test_invalid_comparison():
    a = pd.DataFrame({"value": [1, 2]})
    b = pd.DataFrame({"other": [3, 4]})

    with pytest.raises(ValueError):
        compare_column(a, b, "value")


# 结果导出测试


def test_export_csv():
    data = pd.DataFrame({"value": [1, 2]})

    content = export_csv(data).decode("utf-8-sig")

    assert "value" in content
    assert "1" in content
    assert "2" in content


def test_generate_report():
    original = pd.DataFrame({"value": [1, 1, 2]})

    cleaned = clean_data(original)

    report = generate_report(original, cleaned)

    assert "SensorLab" in report
    assert "原始数据行数：3" in report
    assert "清洗后行数：2" in report
