import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="微生物QC数据模拟器", layout="centered")
st.title("🧪 微生物QC - 环境监测趋势工具")
st.caption("支持上传真实数据（本地保密），或使用模拟数据体验功能")

# --- 核心功能：加载数据 ---
uploaded_file = st.file_uploader("📤 上传你的CSV或Excel文件 (数据仅在你浏览器中运行)", type=["csv", "xlsx"])

# 定义一个变量 df 用来存放最终要分析的数据
df = None

if uploaded_file is not None:
    # 如果上传了真实文件
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.success(f"✅ 成功加载 {len(df)} 行真实数据 (数据未上传至云端)")
    except Exception as e:
        st.error(f"读取文件出错，请检查格式: {e}")
else:
    # --- 如果没上传，执行你的原模拟逻辑（保留按钮） ---
    st.info("💡 未上传数据，使用模拟演示数据")
    if st.button("🎲 生成模拟数据"):
        # 这里放你原来的生成逻辑（日期、房间、菌落数）
        end_date = datetime.today()
        dates = [end_date - timedelta(days=i) for i in range(30, 0, -1)]
        rooms = ["A级灌装间", "B级走廊", "C级配液间"]
        data = []
        for room in rooms:
            if "A级" in room:
                base = 0.5
            elif "B级" in room:
                base = 2.0 
            else:
                base = 5.0
            for d in dates:
                # 加入随机波动，确保大部分<1
                val = max(0, np.random.poisson(lam=base) + np.random.normal(0, 0.5))
                data.append([d.strftime("%Y-%m-%d"), room, round(val, 1)])
        df = pd.DataFrame(data, columns=["日期", "洁净区", "沉降菌数"])
        st.success("✅ 模拟数据生成成功！")

# --- 只有 df 不为空时，才展示平均值和趋势图 ---
if df is not None:
    st.subheader("📊 数据概览")
    st.dataframe(df.head(10))
    
    # 计算平均值（你原本的功能）
    avg = df["沉降菌数"].mean()
    st.metric("整体平均值", f"{avg:.2f} CFU")
    
    # 简单趋势图（按日期分组的均值）
    trend_df = df.groupby("日期")["沉降菌数"].mean().reset_index()
    st.line_chart(trend_df.set_index("日期"))
else:
    st.info("⏳ 等待加载数据...")
