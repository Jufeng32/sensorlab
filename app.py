import streamlit as st

from sensorlab.cleaning import clean_data
from sensorlab.data_io import load_csv
from sensorlab.statistics import describe_numeric


st.set_page_config(
    page_title="SensorLab",
    page_icon="📊",
    layout="wide",
)

st.title("📊 SensorLab")
st.caption("实验数据分析与可视化工具")

st.sidebar.header("数据来源")

source = st.sidebar.radio(
    "请选择数据来源",
    ["使用示例数据", "上传CSV文件"],
)

sample_data = b"""Time,Temperature,Pressure
0,23.5,101.2
1,24.1,101.3
2,,101.1
3,25.2,101.5
4,24.7,101.4
4,24.7,101.4
5,23.9,101.2
6,39.8,101.6
"""

content = None

if source == "上传CSV文件":
    uploaded_file = st.sidebar.file_uploader(
        "选择实验数据文件",
        type=["csv"],
    )

    if uploaded_file is not None:
        content = uploaded_file.getvalue()
else:
    content = sample_data

if content is None:
    st.info("请上传CSV文件或选择示例数据。")
    st.stop()

try:
    data = load_csv(content)
except ValueError as exc:
    st.error(str(exc))
    st.stop()

st.success("数据读取成功！")

col1, col2, col3 = st.columns(3)

col1.metric("数据行数", len(data))
col2.metric("数据列数", len(data.columns))
col3.metric(
    "缺失值数量",
    int(data.isna().sum().sum()),
)

st.sidebar.header("数据清洗设置")

remove_duplicates = st.sidebar.checkbox(
    "删除重复行",
    value=True,
)

methods = {
    "保留缺失值": "keep",
    "删除含缺失值的行": "drop",
    "使用平均值填充": "mean",
    "使用中位数填充": "median",
}

selected_method = st.sidebar.selectbox(
    "缺失值处理方式",
    list(methods.keys()),
)

cleaned = clean_data(
    data,
    remove_duplicates=remove_duplicates,
    missing_method=methods[selected_method],
)

tab1, tab2, tab3 = st.tabs(
    ["原始数据", "数据清洗", "统计分析"]
)

with tab1:
    st.subheader("原始数据预览")
    st.dataframe(data)

    st.subheader("数据基本信息")
    st.write(data.dtypes.astype(str))

with tab2:
    st.subheader("数据清洗结果")

    col1, col2, col3 = st.columns(3)

    col1.metric("原始行数", len(data))
    col2.metric("清洗后行数", len(cleaned))
    col3.metric(
        "剩余缺失值",
        int(cleaned.isna().sum().sum()),
    )

    st.dataframe(cleaned)

    if cleaned.isna().any().any():
        st.info("清洗后的数据仍包含缺失值。")

with tab3:
    st.subheader("描述性统计分析")

    statistics = describe_numeric(cleaned)

    if statistics.empty:
        st.warning("没有可用于统计分析的数值数据。")
    else:
        st.dataframe(statistics)