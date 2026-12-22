from io import BytesIO

import pandas as pd


def load_csv(content: bytes) -> pd.DataFrame:
    """读取并检查 CSV 实验数据。"""

    if not content:
        raise ValueError("CSV文件为空。")

    try:
        data = pd.read_csv(BytesIO(content))
    except UnicodeDecodeError:
        try:
            data = pd.read_csv(
                BytesIO(content), encoding="gb18030"
            )
        except (
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError,
        ) as exc:
            raise ValueError("无法读取CSV文件。") from exc
    except (
        pd.errors.ParserError,
        pd.errors.EmptyDataError,
    ) as exc:
        raise ValueError("CSV文件格式不正确。") from exc

    if data.empty:
        raise ValueError("CSV文件中没有有效数据。")

    return data