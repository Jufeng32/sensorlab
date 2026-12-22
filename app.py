import streamlit as st

from sensorlab.data_io import load_csv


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
2,23.8,101.1
3,25.2,101.5
4,24.7,101.4
5,23.9,101.2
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
else:
    try:
        data = load_csv(content)
    except ValueError as exc:
        st.error(str(exc))
    else:
        st.success("数据读取成功！")

        col1, col2, col3 = st.columns(3)

        col1.metric("数据行数", len(data))
        col2.metric("数据列数", len(data.columns))
        col3.metric("缺失值数量", int(data.isna().sum().sum()))

        st.subheader("数据预览")
        st.dataframe(data)

        st.subheader("数据基本信息")
        st.write(data.dtypes.astype(str))