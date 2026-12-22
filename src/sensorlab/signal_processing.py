import numpy as np
import pandas as pd


def moving_average(
    signal: pd.Series,
    window: int = 3,
) -> pd.Series:
    """使用移动平均方法对信号进行平滑处理。"""

    if window < 1:
        raise ValueError("窗口大小必须大于0。")

    values = signal.astype(float).replace(
        [np.inf, -np.inf], np.nan
    )

    return values.rolling(
        window=window,
        min_periods=1,
    ).mean()


def detect_outliers(
    signal: pd.Series,
    multiplier: float = 1.5,
) -> pd.Series:
    """使用IQR方法检测异常值。"""

    if multiplier <= 0:
        raise ValueError("IQR系数必须大于0。")

    values = signal.astype(float).replace(
        [np.inf, -np.inf], np.nan
    )

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    lower = q1 - multiplier * iqr
    upper = q3 + multiplier * iqr

    return (values < lower) | (values > upper)