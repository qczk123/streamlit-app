import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

# ========== 1. 页面设置 ==========
st.set_page_config(page_title="微生物QC数据模拟器", layout="centered")
st.title("🧪 微生物QC - 环境监测数据模拟与快筛")
st.caption("模拟A/B/C级洁净区沉降菌数据，一键生成报告")

# ========== 2. 初始化数据（点一下按钮才刷新） ==========
# 如果session_state里没有数据，或者用户点了"生成新数据"，就重新造一批
if 'df' not in st.session_state:
    st.session_state.df = None

# 点击按钮触发数据生成
if st.button("🔄 生成新的模拟数据"):
    # 定义3个洁净级别（A级最严，C级最松）
    rooms = ['A级灌装间', 'B级走廊', 'C级配制间']
    
    # 生成过去30天的日期列表（从今天往前推30天）
    end_date = datetime.today()
    dates = [end_date - timedelta(days=i) for i in range(30, 0, -1)]
    
    data = []
    for date in dates:
        for room in rooms:
            # 根据不同级别设定不同的菌落数基准（泊松分布模拟计数数据）
            if room == 'A级灌装间':
                base_mean = 0.3   # A级通常非常洁净，均值接近0
            elif room == 'B级走廊':
                base_mean = 1.0   # B级稍高
            else:  # C级配制间
                base_mean = 2.5   # C级允许有少量菌落
            
            # 生成基础菌落数
            cfu = np.random.poisson(lam=base_mean)
            
            # 模拟偶尔的"异常波动"（比如人员操作失误导致污染）
            # 5%的概率爆发一次污染，额外加3~8个菌落
            if np.random.rand() < 0.05:
                cfu += np.random.randint(3, 9)
            
            data.append([date.strftime('%Y-%m-%d'), room, cfu])
    
    # 转成DataFrame
    df = pd.DataFrame(data, columns=['日期', '房间', '菌落数(cfu)'])
    st.session_state.df = df  # 存进缓存，防止页面刷新丢失

# ========== 3. 展示数据和分析结果 ==========
df = st.session_state.df

if df is not None:
    # ---- 3.1 原始数据预览 ----
    st.subheader("📋 模拟原始数据（最近5条）")
    st.dataframe(df.head(10), use_container_width=True)
    st.caption(f"总记录数：{len(df)} 条 | 涉及房间：{df['房间'].nunique()} 个")

    # ---- 3.2 核心指标卡片（QC最关心的几个数） ----
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📊 总样本数", len(df))
    col2.metric("🧫 总平均菌落", f"{df['菌落数(cfu)'].mean():.2f}")
    col3.metric("📈 最高菌落数", df['菌落数(cfu)'].max())
    col4.metric("🏠 涉及房间数", df['房间'].nunique())

    st.divider()

    # ---- 3.3 按房间分组统计（重要！） ----
    st.subheader("📊 各房间统计对比")
    # 用groupby计算每个房间的平均值、最大值、超标次数（>5cfu视为超标）
    stats = df.groupby('房间')['菌落数(cfu)'].agg(['mean', 'max', 'count']).reset_index()
    stats.columns = ['房间', '平均菌落数', '最大菌落数', '检测次数']
    
    # 再算一个"超标次数"列
    exceed_counts = df[df['菌落数(cfu)'] > 5].groupby('房间').size()
    stats['超标次数(>5)'] = stats['房间'].map(exceed_counts).fillna(0).astype(int)
    
    # 显示表格
    st.dataframe(stats, use_container_width=True)

    # ---- 3.4 画柱状图（平均菌落数对比） ----
    st.subheader("📈 各房间平均菌落数对比")
    # Streamlit自带柱状图，一行代码搞定
    st.bar_chart(data=stats.set_index('房间')['平均菌落数'])

    # ---- 3.5 超标预警（最实用的功能） ----
    st.divider()
    st.subheader("🚨 超标预警（菌落数 > 5 cfu/皿）")
    
    exceed_df = df[df['菌落数(cfu)'] > 5]
    if len(exceed_df) > 0:
        st.error(f"⚠️ 发现 {len(exceed_df)} 条超标记录，请关注以下点位：")
        st.dataframe(exceed_df, use_container_width=True)
        
        # 统计哪个房间超标最多
        top_room = exceed_df['房间'].value_counts().index[0]
        st.warning(f"🔥 超标最频繁的房间是：**{top_room}**，建议优先清洁消毒。")
    else:
        st.success("✅ 所有点位菌落数均在合格范围内，环境状态良好！")

    # ---- 3.6 一键导出结果（可选） ----
    st.divider()
    # 把统计结果转成csv供下载（简单模拟报告）
    csv = stats.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 下载统计报告 (CSV格式)",
        data=csv,
        file_name=f"环境监测快报_{datetime.today().strftime('%Y%m%d')}.csv",
        mime='text/csv',
    )

else:
    # 首次打开页面，还没点按钮时的提示
    st.info("👆 点击上面的 **'生成新的模拟数据'** 按钮开始体验")

# ========== 底部注释 ==========
st.caption("💡 数据纯属模拟，用于演示Streamlit在QC场景中的应用 | 超标阈值设为 5 cfu/皿")
