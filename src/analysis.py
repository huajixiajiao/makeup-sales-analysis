"""
美妆销售数据深度分析脚本（中文版）
================================
分析维度：品牌、品类、国家、渠道、支付方式、季节性、价格弹性
输出：16张中文图表 + 完整分析结果JSON
"""

import os
import sys

# ============ 必须在 import matplotlib 之前设置环境变量 ============
# 将 matplotlib 缓存目录重定向到项目内（避免沙盒限制的用户目录写入）
_MPL_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.mpl_cache')
os.makedirs(_MPL_CACHE, exist_ok=True)
os.environ['MPLBACKEND'] = 'Agg'
os.environ['MPLCONFIGDIR'] = _MPL_CACHE
# 强制 stdout 使用 UTF-8（Windows 默认 GBK 会导致中文/特殊字符报错）
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ============ 中文字体配置 ============
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'PingFang SC', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

# ============ 路径配置 ============
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, 'data', 'makeup_sales_dataset_2025.xlsx')
OUT_DIR = os.path.join(BASE_DIR, 'charts')
os.makedirs(OUT_DIR, exist_ok=True)

# ============ 配色方案 ============
C_BRAND = '#534AB7'    # 品牌-紫色
C_PRODUCT = '#1D9E75'  # 品类-绿色
C_COUNTRY = '#D85A30'  # 国家-橙红
C_CHANNEL = '#185FA5'  # 渠道-蓝色
C_PAYMENT = '#EF9F27'  # 支付-橙黄
C_RED = '#E24B4A'      # 强调红
C_GREEN = '#3B6D11'    # 强调绿

# ============ 数据加载与预处理 ============
def load_data():
    """加载Excel数据并添加时间维度辅助列"""
    df = pd.read_excel(DATA_PATH)
    df['月份'] = df['Date'].dt.month
    df['季度'] = df['Date'].dt.quarter
    df['价格带'] = pd.cut(df['Price_USD'], bins=[0, 30, 60, 90, 120],
                          labels=['$5-30', '$30-60', '$60-90', '$90-120'])
    return df


# ============ 阶段一：描述性分析 ============
def chart_01_monthly_trend(df):
    """图1：月度销售额与订单量趋势"""
    fig, ax1 = plt.subplots(figsize=(10, 4))
    monthly = df.groupby('月份').agg(收入=('Revenue_USD', 'sum'),
                                      订单数=('Sale_ID', 'count'))
    ax1.bar(monthly.index, monthly['收入'], color=C_CHANNEL, alpha=0.7, label='销售额(美元)')
    ax1.set_xlabel('月份', fontsize=11)
    ax1.set_ylabel('销售额 (美元)', color=C_CHANNEL, fontsize=11)
    ax1.tick_params(axis='y', labelcolor=C_CHANNEL)
    ax2 = ax1.twinx()
    ax2.plot(monthly.index, monthly['订单数'], color=C_RED,
             marker='o', linewidth=2, label='订单数')
    ax2.set_ylabel('订单数', color=C_RED, fontsize=11)
    ax2.tick_params(axis='y', labelcolor=C_RED)
    plt.title('2025年月度销售额与订单量趋势', fontsize=14, fontweight='bold')
    fig.legend(loc='upper right', bbox_to_anchor=(0.9, 0.95), fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '01_月度销售趋势.png'))
    plt.close()


def chart_02_brand_revenue(df):
    """图2：品牌收入排名"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    brand_rev = df.groupby('Brand')['Revenue_USD'].sum().sort_values(ascending=True)
    bars = ax.barh(brand_rev.index, brand_rev.values, color=C_BRAND, alpha=0.8)
    for bar, val in zip(bars, brand_rev.values):
        ax.text(val + 500, bar.get_y() + bar.get_height() / 2,
                f'${val:,.0f}', va='center', fontsize=10)
    ax.set_xlabel('收入 (美元)', fontsize=11)
    ax.set_title('各品牌累计收入排名', fontsize=14, fontweight='bold')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '02_品牌收入排名.png'))
    plt.close()


def chart_03_product_revenue(df):
    """图3：品类收入排名"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    prod_rev = df.groupby('Product_Type')['Revenue_USD'].sum().sort_values(ascending=True)
    colors_prod = plt.cm.Set2(np.linspace(0, 1, len(prod_rev)))
    bars = ax.barh(prod_rev.index, prod_rev.values, color=colors_prod, alpha=0.85)
    for bar, val in zip(bars, prod_rev.values):
        ax.text(val + 300, bar.get_y() + bar.get_height() / 2,
                f'${val:,.0f}', va='center', fontsize=10)
    ax.set_xlabel('收入 (美元)', fontsize=11)
    ax.set_title('各品类累计收入排名', fontsize=14, fontweight='bold')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '03_品类收入排名.png'))
    plt.close()


def chart_04_country_revenue(df):
    """图4：国家收入排名"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    country_rev = df.groupby('Country')['Revenue_USD'].sum().sort_values(ascending=True)
    bars = ax.barh(country_rev.index, country_rev.values, color=C_COUNTRY, alpha=0.8)
    for bar, val in zip(bars, country_rev.values):
        ax.text(val + 300, bar.get_y() + bar.get_height() / 2,
                f'${val:,.0f}', va='center', fontsize=10)
    ax.set_xlabel('收入 (美元)', fontsize=11)
    ax.set_title('各国累计收入排名', fontsize=14, fontweight='bold')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '04_国家收入排名.png'))
    plt.close()


def chart_05_channel_payment(df):
    """图5：渠道与支付结构"""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    ch_rev = df.groupby('Sales_Channel')['Revenue_USD'].sum()
    axes[0].pie(ch_rev, labels=ch_rev.index, autopct='%1.1f%%',
                colors=['#378ADD', '#5DCAA5', '#FAC775', '#F0997B'], startangle=90)
    axes[0].set_title('销售渠道收入占比', fontsize=13, fontweight='bold')

    pay_rev = df.groupby('Payment_Method')['Revenue_USD'].sum()
    axes[1].pie(pay_rev, labels=pay_rev.index, autopct='%1.1f%%',
                colors=[C_GREEN, C_PAYMENT, C_RED], startangle=90)
    axes[1].set_title('支付方式收入占比', fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '05_渠道支付结构.png'))
    plt.close()


def chart_06_distribution(df):
    """图6：价格与销量分布"""
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].hist(df['Price_USD'], bins=25, color=C_BRAND, alpha=0.7, edgecolor='white')
    axes[0].axvline(df['Price_USD'].mean(), color=C_RED, linestyle='--', linewidth=2,
                    label=f'均值: ${df["Price_USD"].mean():.1f}')
    axes[0].set_xlabel('价格 (美元)', fontsize=11)
    axes[0].set_ylabel('频次', fontsize=11)
    axes[0].set_title('价格分布', fontsize=13, fontweight='bold')
    axes[0].legend()

    axes[1].hist(df['Units_Sold'], bins=25, color=C_PRODUCT, alpha=0.7, edgecolor='white')
    axes[1].axvline(df['Units_Sold'].mean(), color=C_RED, linestyle='--', linewidth=2,
                    label=f'均值: {df["Units_Sold"].mean():.1f}')
    axes[1].set_xlabel('销量 (件)', fontsize=11)
    axes[1].set_ylabel('频次', fontsize=11)
    axes[1].set_title('销量分布', fontsize=13, fontweight='bold')
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '06_价格销量分布.png'))
    plt.close()


# ============ 阶段二：诊断性分析 ============
def chart_07_brand_product_heatmap(df):
    """图7：品牌×品类热力图"""
    fig, ax = plt.subplots(figsize=(11, 5))
    bp = df.pivot_table(values='Revenue_USD', index='Brand', columns='Product_Type',
                        aggfunc='sum', fill_value=0)
    im = ax.imshow(bp.values, cmap='YlOrRd', aspect='auto')
    ax.set_xticks(range(len(bp.columns)))
    ax.set_xticklabels(bp.columns, rotation=45, ha='right')
    ax.set_yticks(range(len(bp.index)))
    ax.set_yticklabels(bp.index)
    for i in range(len(bp.index)):
        for j in range(len(bp.columns)):
            val = bp.values[i, j]
            if val > 0:
                ax.text(j, i, f'{val / 1000:.1f}K', ha='center', va='center',
                        fontsize=8, color='black' if val < bp.values.max() * 0.6 else 'white')
    ax.set_title('品牌×品类收入热力图', fontsize=14, fontweight='bold')
    ax.set_xlabel('品类', fontsize=11)
    ax.set_ylabel('品牌', fontsize=11)
    fig.colorbar(im, ax=ax, label='收入 (美元)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '07_品牌品类热力图.png'))
    plt.close()


def chart_08_country_channel_heatmap(df):
    """图8：国家×渠道热力图"""
    fig, ax = plt.subplots(figsize=(11, 5))
    cc = df.pivot_table(values='Revenue_USD', index='Country', columns='Sales_Channel',
                        aggfunc='sum', fill_value=0)
    im = ax.imshow(cc.values, cmap='Blues', aspect='auto')
    ax.set_xticks(range(len(cc.columns)))
    ax.set_xticklabels(cc.columns, rotation=30, ha='right')
    ax.set_yticks(range(len(cc.index)))
    ax.set_yticklabels(cc.index)
    for i in range(len(cc.index)):
        for j in range(len(cc.columns)):
            val = cc.values[i, j]
            if val > 0:
                ax.text(j, i, f'{val / 1000:.0f}K', ha='center', va='center',
                        fontsize=8, color='black' if val < cc.values.max() * 0.6 else 'white')
    ax.set_title('国家×渠道收入热力图', fontsize=14, fontweight='bold')
    ax.set_xlabel('渠道', fontsize=11)
    ax.set_ylabel('国家', fontsize=11)
    fig.colorbar(im, ax=ax, label='收入 (美元)')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '08_国家渠道热力图.png'))
    plt.close()


def chart_09_price_units_scatter(df):
    """图9：价格×销量散点图"""
    fig, ax = plt.subplots(figsize=(10, 5))
    scatter = ax.scatter(df['Price_USD'], df['Units_Sold'], c=df['Revenue_USD'],
                         cmap='YlOrRd', alpha=0.6, edgecolors='gray', linewidths=0.3)
    ax.set_xlabel('价格 (美元)', fontsize=11)
    ax.set_ylabel('销量 (件)', fontsize=11)
    ax.set_title('价格与销量散点图（颜色深浅代表收入）', fontsize=14, fontweight='bold')
    fig.colorbar(scatter, ax=ax, label='收入 (美元)')

    # 添加趋势线
    z = np.polyfit(df['Price_USD'], df['Units_Sold'], 1)
    p = np.poly1d(z)
    x_line = np.linspace(df['Price_USD'].min(), df['Price_USD'].max(), 100)
    ax.plot(x_line, p(x_line), '--', color=C_RED, linewidth=2, label=f'趋势线 (斜率={z[0]:.3f})')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '09_价格销量散点图.png'))
    plt.close()


def chart_10_seasonal_product(df):
    """图10：品类季节性趋势"""
    fig, ax = plt.subplots(figsize=(11, 5))
    mp = df.pivot_table(values='Revenue_USD', index='Product_Type', columns='月份',
                        aggfunc='sum', fill_value=0)
    for pt in mp.index:
        ax.plot(mp.columns, mp.loc[pt], marker='o', linewidth=1.5, markersize=4, label=pt)
    ax.set_xlabel('月份', fontsize=11)
    ax.set_ylabel('收入 (美元)', fontsize=11)
    ax.set_title('各品类月度季节性趋势', fontsize=14, fontweight='bold')
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    ax.set_xticks(range(1, 13))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '10_品类季节性.png'))
    plt.close()


def chart_11_payment_channel(df):
    """图11：支付方式×渠道"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    pc = df.pivot_table(values='Revenue_USD', index='Sales_Channel',
                        columns='Payment_Method', aggfunc='sum', fill_value=0)
    pc.plot(kind='bar', stacked=False, ax=ax,
            color=[C_GREEN, C_PAYMENT, C_RED], alpha=0.8, edgecolor='white')
    ax.set_xlabel('销售渠道', fontsize=11)
    ax.set_ylabel('收入 (美元)', fontsize=11)
    ax.set_title('不同渠道的支付方式收入分布', fontsize=14, fontweight='bold')
    ax.legend(title='支付方式', fontsize=9)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=0)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '11_支付渠道交叉.png'))
    plt.close()


# ============ 阶段三：细分深度分析 ============
def chart_12_brand_competitiveness(df):
    """图12：品牌竞争力评估"""
    fig, ax1 = plt.subplots(figsize=(11, 5))
    brand_stats = df.groupby('Brand').agg(收入=('Revenue_USD', 'sum'),
                                          均价=('Price_USD', 'mean'),
                                          订单数=('Sale_ID', 'count'))
    brand_stats['份额'] = brand_stats['收入'] / brand_stats['收入'].sum() * 100
    brand_stats = brand_stats.sort_values('收入', ascending=False)

    bars = ax1.bar(brand_stats.index, brand_stats['份额'],
                   color=C_BRAND, alpha=0.7, label='市场份额')
    for bar, val in zip(bars, brand_stats['份额']):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 0.2,
                 f'{val:.1f}%', ha='center', fontsize=9)
    ax1.set_ylabel('市场份额 (%)', color=C_BRAND, fontsize=11)
    ax1.tick_params(axis='y', labelcolor=C_BRAND)
    ax1.set_xticklabels(brand_stats.index, rotation=30, ha='right')

    ax2 = ax1.twinx()
    ax2.plot(brand_stats.index, brand_stats['均价'], color=C_RED,
             marker='D', linewidth=2, label='均价')
    ax2.set_ylabel('均价 (美元)', color=C_RED, fontsize=11)
    ax2.tick_params(axis='y', labelcolor=C_RED)
    plt.title('品牌竞争力：市场份额与均价对比', fontsize=14, fontweight='bold')
    fig.legend(loc='upper right', bbox_to_anchor=(0.9, 0.95), fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '12_品牌竞争力.png'))
    plt.close()


def chart_13_price_band(df):
    """图13：价格带策略分析"""
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    pb_rev = df.groupby('价格带', observed=True).agg(收入=('Revenue_USD', 'sum'),
                                                     订单数=('Sale_ID', 'count'),
                                                     平均件数=('Units_Sold', 'mean'))
    axes[0].bar(pb_rev.index.astype(str), pb_rev['收入'],
                color=['#B5D4F4', '#378ADD', '#185FA5', '#0C447C'], alpha=0.85)
    for i, (idx, row) in enumerate(pb_rev.iterrows()):
        axes[0].text(i, row['收入'] + 500,
                     f"${row['收入'] / 1000:.1f}K\n({row['订单数']}单)", ha='center', fontsize=9)
    axes[0].set_ylabel('收入 (美元)', fontsize=11)
    axes[0].set_title('各价格带收入贡献', fontsize=13, fontweight='bold')
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))

    axes[1].bar(pb_rev.index.astype(str), pb_rev['平均件数'],
                color=C_PRODUCT, alpha=0.8)
    for i, (idx, row) in enumerate(pb_rev.iterrows()):
        axes[1].text(i, row['平均件数'] + 0.3, f"{row['平均件数']:.1f}", ha='center', fontsize=10)
    axes[1].set_ylabel('平均销量 (件/单)', fontsize=11)
    axes[1].set_title('各价格带平均订单量', fontsize=13, fontweight='bold')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '13_价格带分析.png'))
    plt.close()


def chart_14_channel_efficiency(df):
    """图14：渠道效率对比"""
    fig, ax = plt.subplots(figsize=(10, 5))
    ch_eff = df.groupby('Sales_Channel').agg(
        收入=('Revenue_USD', 'sum'),
        订单数=('Sale_ID', 'count'),
        客单价=('Revenue_USD', 'mean'),
        平均件数=('Units_Sold', 'mean')
    ).sort_values('收入', ascending=False)

    x = np.arange(len(ch_eff))
    w = 0.35
    bars1 = ax.bar(x - w / 2, ch_eff['客单价'], w, color=C_CHANNEL, alpha=0.8, label='客单价')
    bars2 = ax.bar(x + w / 2, ch_eff['平均件数'], w * 3, color=C_PAYMENT, alpha=0.8, label='平均件数')

    for bar, val in zip(bars1, ch_eff['客单价']):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 30, f'${val:.0f}', ha='center', fontsize=9)
    for bar, val in zip(bars2, ch_eff['平均件数']):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 0.3, f'{val:.1f}', ha='center', fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(ch_eff.index, rotation=15)
    ax.set_xlabel('销售渠道', fontsize=11)
    ax.set_title('各渠道效率对比', fontsize=14, fontweight='bold')
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '14_渠道效率.png'))
    plt.close()


def chart_15_quarterly(df):
    """图15：季度收入概览"""
    fig, ax = plt.subplots(figsize=(10, 4.5))
    qt = df.groupby('季度').agg(收入=('Revenue_USD', 'sum'),
                                 订单数=('Sale_ID', 'count'))
    ax.bar(qt.index, qt['收入'],
           color=['#B5D4F4', '#378ADD', '#185FA5', '#0C447C'], alpha=0.85, width=0.6)
    for q, row in qt.iterrows():
        ax.text(q, row['收入'] + 1000,
                f"${row['收入'] / 1000:.1f}K\n{row['订单数']}单", ha='center', fontsize=10)
    ax.set_xlabel('季度', fontsize=11)
    ax.set_ylabel('收入 (美元)', fontsize=11)
    ax.set_title('2025年各季度收入对比', fontsize=14, fontweight='bold')
    ax.set_xticks([1, 2, 3, 4])
    ax.set_xticklabels(['Q1', 'Q2', 'Q3', 'Q4'])
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '15_季度收入.png'))
    plt.close()


def chart_16_brand_country_top(df):
    """图16：品牌×国家Top组合"""
    fig, ax = plt.subplots(figsize=(11, 5))
    bc = df.groupby(['Brand', 'Country'])['Revenue_USD'].sum().reset_index()
    bc_top = bc.sort_values('Revenue_USD', ascending=False).head(15)
    ax.barh(range(len(bc_top)), bc_top['Revenue_USD'].values,
            color=C_COUNTRY, alpha=0.8)
    labels = [f"{r['Brand']} - {r['Country']}" for _, r in bc_top.iterrows()]
    ax.set_yticks(range(len(bc_top)))
    ax.set_yticklabels(labels, fontsize=9)
    for i, val in enumerate(bc_top['Revenue_USD'].values):
        ax.text(val + 100, i, f'${val:,.0f}', va='center', fontsize=8)
    ax.set_xlabel('收入 (美元)', fontsize=11)
    ax.set_title('Top 15 品牌-国家收入组合', fontsize=14, fontweight='bold')
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: f'${x / 1000:.0f}K'))
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '16_品牌国家Top组合.png'))
    plt.close()


# ============ 计算关键洞察 ============
def compute_insights(df):
    """汇总所有分析洞察，返回结构化数据"""
    results = {}

    # 核心KPI
    results['kpi'] = {
        '总销售额': round(df['Revenue_USD'].sum(), 2),
        '总订单数': int(len(df)),
        '总销量': int(df['Units_Sold'].sum()),
        '平均客单价': round(df['Revenue_USD'].mean(), 2),
        '平均售价': round(df['Price_USD'].mean(), 2),
        '平均件数': round(df['Units_Sold'].mean(), 1),
        '价格区间': f"${df['Price_USD'].min():.2f} - ${df['Price_USD'].max():.2f}"
    }

    # 品牌
    brand_stats = df.groupby('Brand').agg(
        收入=('Revenue_USD', 'sum'),
        均价=('Price_USD', 'mean'),
        订单数=('Sale_ID', 'count')
    ).round(2)
    brand_stats['份额'] = (brand_stats['收入'] / brand_stats['收入'].sum() * 100).round(1)
    results['品牌'] = brand_stats.sort_values('收入', ascending=False).to_dict('index')

    # 品类
    prod_stats = df.groupby('Product_Type').agg(
        收入=('Revenue_USD', 'sum'),
        订单数=('Sale_ID', 'count'),
        均价=('Price_USD', 'mean')
    ).round(2)
    results['品类'] = prod_stats.sort_values('收入', ascending=False).to_dict('index')

    # 国家
    country_stats = df.groupby('Country').agg(
        收入=('Revenue_USD', 'sum'),
        订单数=('Sale_ID', 'count'),
        客单价=('Revenue_USD', 'mean')
    ).round(2)
    results['国家'] = country_stats.sort_values('收入', ascending=False).to_dict('index')

    # 渠道
    channel_stats = df.groupby('Sales_Channel').agg(
        收入=('Revenue_USD', 'sum'),
        订单数=('Sale_ID', 'count'),
        客单价=('Revenue_USD', 'mean'),
        平均件数=('Units_Sold', 'mean')
    ).round(2)
    results['渠道'] = channel_stats.sort_values('收入', ascending=False).to_dict('index')

    # 季度
    q_stats = df.groupby('季度').agg(
        收入=('Revenue_USD', 'sum'),
        订单数=('Sale_ID', 'count')
    ).round(2)
    results['季度'] = q_stats.to_dict('index')

    # 相关性
    results['相关性'] = {
        '价格_销量': round(df['Price_USD'].corr(df['Units_Sold']), 4),
        '价格_收入': round(df['Price_USD'].corr(df['Revenue_USD']), 4),
        '销量_收入': round(df['Units_Sold'].corr(df['Revenue_USD']), 4)
    }

    # Top 10大单
    top_deals = df.nlargest(10, 'Revenue_USD')[
        ['Brand', 'Product_Type', 'Country', 'Sales_Channel', 'Price_USD', 'Units_Sold', 'Revenue_USD']
    ]
    results['大单Top10'] = top_deals.to_dict('records')

    # 各品类价格弹性
    elasticity = {}
    for pt in df['Product_Type'].unique():
        sub = df[df['Product_Type'] == pt]
        elasticity[pt] = round(sub['Price_USD'].corr(sub['Units_Sold']), 4)
    results['品类弹性'] = elasticity

    # 品牌-品类Top 10
    bp_best = df.groupby(['Brand', 'Product_Type'])['Revenue_USD'].sum().sort_values(ascending=False).head(10)
    results['品牌品类Top10'] = {f"{k[0]} - {k[1]}": round(v, 2) for k, v in bp_best.items()}

    # 季节性峰值
    monthly_product = df.pivot_table(values='Revenue_USD', index='Product_Type',
                                      columns='月份', aggfunc='sum', fill_value=0)
    seasonal_peaks = {}
    for pt in monthly_product.index:
        peak_month = monthly_product.loc[pt].idxmax()
        peak_val = monthly_product.loc[pt].max()
        low_month = monthly_product.loc[pt].idxmin()
        low_val = monthly_product.loc[pt].min()
        seasonal_peaks[pt] = {
            '峰值月份': int(peak_month),
            '峰值收入': round(peak_val, 2),
            '低谷月份': int(low_month),
            '低谷收入': round(low_val, 2),
            '波动倍数': round(peak_val / low_val, 1) if low_val > 0 else 0
        }
    results['季节性'] = seasonal_peaks

    return results


# ============ 主程序 ============
def main():
    print('=' * 60)
    print('美妆销售数据深度分析')
    print('=' * 60)

    df = load_data()
    print(f'\n数据加载完成: {len(df)} 条交易记录')

    # 验证数据完整性
    assert df.isnull().sum().sum() == 0, '数据存在缺失值'
    assert (df['Revenue_USD'] - df['Price_USD'] * df['Units_Sold']).abs().sum() < 1, '收入数据异常'
    print('数据完整性验证通过 [OK]')

    # 生成16张图表
    print('\n[阶段一] 描述性分析图表...')
    chart_01_monthly_trend(df)
    chart_02_brand_revenue(df)
    chart_03_product_revenue(df)
    chart_04_country_revenue(df)
    chart_05_channel_payment(df)
    chart_06_distribution(df)
    print('  [OK] 完成 6 张图表')

    print('[阶段二] 诊断性分析图表...')
    chart_07_brand_product_heatmap(df)
    chart_08_country_channel_heatmap(df)
    chart_09_price_units_scatter(df)
    chart_10_seasonal_product(df)
    chart_11_payment_channel(df)
    print('  [OK] 完成 5 张图表')

    print('[阶段三] 细分深度分析图表...')
    chart_12_brand_competitiveness(df)
    chart_13_price_band(df)
    chart_14_channel_efficiency(df)
    chart_15_quarterly(df)
    chart_16_brand_country_top(df)
    print('  [OK] 完成 5 张图表')

    # 计算关键洞察
    print('\n[汇总] 计算关键洞察...')
    results = compute_insights(df)

    # 保存分析结果
    result_path = os.path.join(BASE_DIR, 'charts', '分析结果.json')
    with open(result_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    print(f'  [OK] 分析结果已保存至: {result_path}')

    print('\n' + '=' * 60)
    print(f'分析完成！共生成 16 张图表 + 1 份数据洞察')
    print(f'总销售额: ${results["kpi"]["总销售额"]:,.2f}')
    print(f'总订单数: {results["kpi"]["总订单数"]}')
    print(f'领先品牌: {list(results["品牌"].keys())[0]}')
    print(f'领先品类: {list(results["品类"].keys())[0]}')
    print(f'领先国家: {list(results["国家"].keys())[0]}')
    print('=' * 60)


if __name__ == '__main__':
    main()
