from sensorlab.comparison import (
    common_numeric_columns,
    compare_column,
)
from sensorlab.export import export_csv, generate_report
import plotly.graph_objects as go
import streamlit as st

from sensorlab.cleaning import clean_data
from sensorlab.data_io import load_csv
from sensorlab.signal_processing import (
    detect_outliers,
    moving_average,
)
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

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "原始数据",
        "数据清洗",
        "统计分析",
        "信号处理与可视化",
        "实验对比",
        "结果导出",
    ]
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


with tab4:
    st.subheader("信号处理与数据可视化")

    numeric_columns = cleaned.select_dtypes(
        include="number"
    ).columns.tolist()

    if cleaned.empty or not numeric_columns:
        st.warning("没有可用于分析的数值数据。")

    else:
        column = st.selectbox(
            "选择分析变量",
            numeric_columns,
            index=min(1, len(numeric_columns) - 1),
        )

        window = st.number_input(
            "移动平均窗口大小",
            min_value=1,
            max_value=len(cleaned),
            value=min(3, len(cleaned)),
            step=1,
        )

        multiplier = st.slider(
            "IQR异常值检测系数",
            0.5,
            3.0,
            1.5,
            0.1,
        )

        signal = cleaned[column]
        smoothed = moving_average(signal, int(window))
        outliers = detect_outliers(signal, multiplier)

        st.metric(
            "检测到的异常值数量",
            int(outliers.sum()),
        )

        if "Time" in cleaned.columns:
            x = cleaned["Time"]
        else:
            x = cleaned.index

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=x,
                y=signal,
                mode="lines+markers",
                name="原始信号",
                line=dict(color="#2563eb"),
            )
        )

        fig.add_trace(
            go.Scatter(
                x=x,
                y=smoothed,
                mode="lines",
                name="平滑信号",
                line=dict(color="#16a34a", dash="dash"),
            )
        )

        fig.add_trace(
            go.Scatter(
                x=x[outliers],
                y=signal[outliers],
                mode="markers",
                name="异常值",
                marker=dict(color="#ef4444", size=12),
            )
        )

        fig.update_layout(
            title=f"{column} 信号分析",
            xaxis_title="Time" if "Time" in cleaned.columns else "数据序号",
            yaxis_title=column,
            template="plotly_white",
        )

        st.plotly_chart(fig)

        st.subheader("数据分布")

        histogram = go.Figure(
            go.Histogram(
                x=signal.dropna(),
                marker_color="#0891b2",
            )
        )

        histogram.update_layout(
            title=f"{column} 数据分布直方图",
            xaxis_title=column,
            yaxis_title="频数",
            template="plotly_white",
        )

        st.plotly_chart(histogram)

        st.subheader("异常值检测结果")

        if outliers.any():
            st.dataframe(cleaned.loc[outliers])
        else:
         st.success("未检测到异常值。")
with tab5:
    st.subheader("多组实验数据对比")

    second_file = st.file_uploader(
        "上传第二组实验数据",
        type=["csv"],
        key="comparison_file",
    )

    if second_file is None:
        st.info("请上传实验B的CSV文件。")

    else:
        try:
            second_data = load_csv(second_file.getvalue())
        except ValueError as exc:
            st.error(str(exc))

        else:
            second_cleaned = clean_data(
                second_data,
                remove_duplicates=remove_duplicates,
                missing_method=methods[selected_method],
            )

            common = common_numeric_columns(
                cleaned, second_cleaned
            )

            if not common:
                st.warning("两组数据没有共同的数值列。")

            else:
                compare_variable = st.selectbox(
                    "选择对比变量",
                    common,
                    key="compare_variable",
                )

                fig_compare = go.Figure()

                if (
                    "Time" in cleaned.columns
                    and "Time" in second_cleaned.columns
                ):
                    x1 = cleaned["Time"]
                    x2 = second_cleaned["Time"]
                    axis_name = "Time"
                else:
                    x1 = cleaned.index
                    x2 = second_cleaned.index
                    axis_name = "数据序号"

                fig_compare.add_trace(
                    go.Scatter(
                        x=x1,
                        y=cleaned[compare_variable],
                        mode="lines+markers",
                        name="实验A",
                        line=dict(color="#2563eb"),
                    )
                )

                fig_compare.add_trace(
                    go.Scatter(
                        x=x2,
                        y=second_cleaned[compare_variable],
                        mode="lines+markers",
                        name="实验B",
                        line=dict(color="#ea580c"),
                    )
                )

                fig_compare.update_layout(
                    title=f"{compare_variable} 实验对比",
                    xaxis_title=axis_name,
                    yaxis_title=compare_variable,
                    template="plotly_white",
                )

                st.plotly_chart(fig_compare)

                st.subheader("统计指标对比")

                comparison_result = compare_column(
                    cleaned,
                    second_cleaned,
                    compare_variable,
                )

                st.dataframe(comparison_result)

                st.download_button(
                    "下载实验对比结果",
                    data=export_csv(
                        comparison_result,
                        include_index=True,
                    ),
                    file_name="comparison_result.csv",
                    mime="text/csv",
)
with tab6:
    st.subheader("分析结果导出")

    st.download_button(
        "下载清洗后的数据",
        data=export_csv(cleaned),
        file_name="cleaned_data.csv",
        mime="text/csv",
    )

    st.download_button(
        "下载统计分析结果",
        data=export_csv(
            describe_numeric(cleaned),
            include_index=True,
        ),
        file_name="statistics.csv",
        mime="text/csv",
    )

    report = generate_report(data, cleaned)

    st.subheader("实验报告预览")

    st.markdown(report)

    st.download_button(
        "下载实验数据分析报告",
        data=report,
        file_name="sensorlab_report.md",
        mime="text/markdown",
    )
