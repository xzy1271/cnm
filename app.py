import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="Python 数据分析实验", layout="wide")

st.title("Python 数据分析交互式看板")
st.caption("实验 4：使用 Streamlit 构建的 Web 应用")
st.write("可以上传自己的 CSV，也可以直接使用内置示例数据，完成数据预览、描述性统计、筛选与可视化。")


@st.cache_data
def demo_data():
    rows = []
    for month in range(1, 13):
        for category, base in [("数码", 12000), ("服饰", 8000), ("食品", 5000)]:
            sales = int(base * (1 + 0.08 * month) + 600 * (month % 3))
            unit_price = 300 if category == "数码" else (150 if category == "服饰" else 80)
            rate = 0.18 if category == "数码" else (0.25 if category == "服饰" else 0.12)
            rows.append({
                "月份": month,
                "品类": category,
                "销售额": sales,
                "订单量": int(sales / unit_price),
                "利润": int(sales * rate),
            })
    return pd.DataFrame(rows)


with st.sidebar:
    st.header("数据设置")
    uploaded = st.file_uploader("上传 CSV 文件", type=["csv"])
    st.markdown("不上传则自动使用内置示例数据（12 个月 × 3 个品类的销售数据）。")

if uploaded is not None:
    df = pd.read_csv(uploaded)
else:
    df = demo_data()

st.header("1. 数据预览")
st.dataframe(df.head(10), width="stretch")
st.write("数据规模：{} 行 × {} 列".format(df.shape[0], df.shape[1]))

st.header("2. 描述性统计")
st.dataframe(df.describe(), width="stretch")
st.write("各列缺失值数量：")
st.write(df.isnull().sum())

st.header("3. 数据筛选")
num_cols = df.select_dtypes(include="number").columns.tolist()
if num_cols:
    filter_col = st.selectbox("选择要筛选的数值列", num_cols)
    low, high = float(df[filter_col].min()), float(df[filter_col].max())
    if low == high:
        high = low + 1
    value_range = st.slider("取值范围", low, high, (low, high))
    filtered = df[(df[filter_col] >= value_range[0]) & (df[filter_col] <= value_range[1])]
    st.write("筛选后剩余 {} 行".format(len(filtered)))
    st.dataframe(filtered, width="stretch")
else:
    filtered = df
    st.info("数据中没有数值列，跳过筛选。")

st.header("4. 可视化")
all_cols = df.columns.tolist()
x_col = st.selectbox("X 轴字段", all_cols, index=0)
y_col = st.selectbox("Y 轴字段", num_cols, index=0) if num_cols else None
chart_type = st.radio("图表类型", ["柱状图", "折线图", "散点图"], horizontal=True)

if y_col and len(filtered) > 0:
    if chart_type == "散点图":
        chart = alt.Chart(filtered).mark_circle(size=70, opacity=0.7).encode(
            x=alt.X(x_col), y=alt.Y(y_col), tooltip=all_cols
        ).interactive()
    else:
        agg = filtered.groupby(x_col, as_index=False)[y_col].sum()
        mark = alt.Chart(agg).mark_bar() if chart_type == "柱状图" else alt.Chart(agg).mark_line(point=True)
        chart = mark.encode(x=alt.X(x_col), y=alt.Y(y_col)).interactive()
    st.altair_chart(chart, width="stretch")
else:
    st.info("请保证数据中至少有一个数值列。")

st.divider()
st.caption("Powered by Streamlit + pandas + Altair")
