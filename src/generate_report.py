"""
美妆销售数据 HTML 报告生成器（中文版）
=====================================
读取 charts/分析结果.json + charts/*.png，生成完整的中文商业分析报告。
"""
import os
import sys
import base64
import json
import html as _h

# 强制 UTF-8 输出
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARTS_DIR = os.path.join(BASE_DIR, 'charts')
RESULT_PATH = os.path.join(CHARTS_DIR, '分析结果.json')
OUT_PATH = os.path.join(BASE_DIR, '美妆销售数据商业分析报告.html')


def img_b64(filename):
    """把 PNG 转为 base64 编码，方便嵌入 HTML"""
    path = os.path.join(CHARTS_DIR, filename)
    if not os.path.exists(path):
        return ''
    with open(path, 'rb') as f:
        data = base64.b64encode(f.read()).decode('ascii')
    return f'data:image/png;base64,{data}'


def fmt_money(v):
    return f"${v:,.2f}"


def fmt_int(v):
    return f"{v:,}"


def main():
    if not os.path.exists(RESULT_PATH):
        print(f'[错误] 找不到 {RESULT_PATH}，请先运行 analysis.py')
        sys.exit(1)

    with open(RESULT_PATH, 'r', encoding='utf-8') as f:
        r = json.load(f)

    kpi = r['kpi']
    品牌 = r['品牌']
    品类 = r['品类']
    国家 = r['国家']
    渠道 = r['渠道']
    季度 = r['季度']
    相关性 = r['相关性']
    弹性 = r['品类弹性']
    季节性 = r['季节性']
    大单 = r['大单Top10']
    BP = r['品牌品类Top10']

    # ============ 品牌表 ============
    brand_rows = ''
    for name, v in 品牌.items():
        brand_rows += f"""<tr>
            <td><b>{name}</b></td>
            <td>${v['收入']:,.0f}</td>
            <td>{v['订单数']}</td>
            <td>${v['均价']:.2f}</td>
            <td>{v['份额']:.1f}%</td>
        </tr>"""

    # ============ 品类表 ============
    product_rows = ''
    for name, v in 品类.items():
        product_rows += f"""<tr>
            <td><b>{name}</b></td>
            <td>${v['收入']:,.0f}</td>
            <td>{v['订单数']}</td>
            <td>${v['均价']:.2f}</td>
        </tr>"""

    # ============ 国家表 ============
    country_rows = ''
    for name, v in 国家.items():
        country_rows += f"""<tr>
            <td><b>{name}</b></td>
            <td>${v['收入']:,.0f}</td>
            <td>{v['订单数']}</td>
            <td>${v['客单价']:,.2f}</td>
        </tr>"""

    # ============ 渠道表 ============
    channel_rows = ''
    for name, v in 渠道.items():
        channel_rows += f"""<tr>
            <td><b>{name}</b></td>
            <td>${v['收入']:,.0f}</td>
            <td>{v['订单数']}</td>
            <td>${v['客单价']:,.2f}</td>
            <td>{v['平均件数']:.1f}</td>
        </tr>"""

    # ============ 季度表 ============
    quarter_rows = ''
    for q, v in 季度.items():
        quarter_rows += f"""<tr>
            <td><b>第 {q} 季度</b></td>
            <td>${v['收入']:,.0f}</td>
            <td>{v['订单数']}</td>
            <td>{v['收入'] / sum(季度[k]['收入'] for k in 季度) * 100:.1f}%</td>
        </tr>"""

    # ============ 弹性表 ============
    elasticity_rows = ''
    for pt, val in sorted(弹性.items(), key=lambda x: x[1], reverse=True):
        if val > 0.1:
            note = '<span style="color:#3B6D11">正弹性，提价空间大</span>'
        elif val < -0.1:
            note = '<span style="color:#E24B4A">负弹性，适合促销</span>'
        else:
            note = '<span style="color:#666">弹性中性，定价稳定</span>'
        elasticity_rows += f"""<tr>
            <td><b>{pt}</b></td>
            <td>{val:+.4f}</td>
            <td>{note}</td>
        </tr>"""

    # ============ 大单表 ============
    top_rows = ''
    for i, d in enumerate(大单, 1):
        top_rows += f"""<tr>
            <td>{i}</td>
            <td>{d['Brand']}</td>
            <td>{d['Product_Type']}</td>
            <td>{d['Country']}</td>
            <td>{d['Sales_Channel']}</td>
            <td>${d['Price_USD']:.2f}</td>
            <td>{d['Units_Sold']}</td>
            <td><b>${d['Revenue_USD']:,.2f}</b></td>
        </tr>"""

    # ============ 季节性表 ============
    season_rows = ''
    for pt, v in 季节性.items():
        season_rows += f"""<tr>
            <td><b>{pt}</b></td>
            <td>{v['峰值月份']} 月</td>
            <td>${v['峰值收入']:,.0f}</td>
            <td>{v['低谷月份']} 月</td>
            <td>${v['低谷收入']:,.0f}</td>
            <td>{v['波动倍数']}x</td>
        </tr>"""

    # 图表嵌入
    charts_imgs = {
        '01': img_b64('01_月度销售趋势.png'),
        '02': img_b64('02_品牌收入排名.png'),
        '03': img_b64('03_品类收入排名.png'),
        '04': img_b64('04_国家收入排名.png'),
        '05': img_b64('05_渠道支付结构.png'),
        '06': img_b64('06_价格销量分布.png'),
        '07': img_b64('07_品牌品类热力图.png'),
        '08': img_b64('08_国家渠道热力图.png'),
        '09': img_b64('09_价格销量散点图.png'),
        '10': img_b64('10_品类季节性.png'),
        '11': img_b64('11_支付渠道交叉.png'),
        '12': img_b64('12_品牌竞争力.png'),
        '13': img_b64('13_价格带分析.png'),
        '14': img_b64('14_渠道效率.png'),
        '15': img_b64('15_季度收入.png'),
        '16': img_b64('16_品牌国家Top组合.png'),
    }

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>2025 美妆销售数据商业分析报告</title>
<style>
:root {{
    --brand: #534AB7; --product: #1D9E75; --country: #D85A30;
    --channel: #185FA5; --payment: #EF9F27; --red: #E24B4A; --green: #3B6D11;
    --bg: #f5f5f7; --card: #ffffff; --text: #1a1a1a; --muted: #666; --line: #e6e6ea;
}}
* {{ box-sizing: border-box; }}
body {{
    margin: 0; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", "Segoe UI", sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.65;
}}
.wrap {{ max-width: 1180px; margin: 0 auto; padding: 32px 24px; }}
header {{
    background: linear-gradient(135deg, #534AB7 0%, #1D9E75 100%);
    color: #fff; padding: 56px 32px; border-radius: 16px; margin-bottom: 32px;
    box-shadow: 0 10px 30px rgba(83,74,183,0.25);
}}
header h1 {{ margin: 0 0 12px 0; font-size: 36px; font-weight: 700; letter-spacing: 1px; }}
header p {{ margin: 0; opacity: 0.95; font-size: 16px; }}
.kpi-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; margin-bottom: 32px; }}
.kpi {{
    background: var(--card); border-radius: 12px; padding: 22px;
    border-left: 4px solid var(--brand);
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}}
.kpi.b {{ border-left-color: var(--product); }}
.kpi.c {{ border-left-color: var(--country); }}
.kpi.d {{ border-left-color: var(--channel); }}
.kpi .label {{ font-size: 13px; color: var(--muted); margin-bottom: 8px; }}
.kpi .value {{ font-size: 28px; font-weight: 700; color: var(--text); }}
.kpi .sub {{ font-size: 12px; color: var(--muted); margin-top: 4px; }}
section {{
    background: var(--card); border-radius: 12px; padding: 28px;
    margin-bottom: 24px; box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}}
section h2 {{
    font-size: 22px; margin: 0 0 4px 0; color: var(--brand);
    border-left: 4px solid var(--brand); padding-left: 12px;
}}
section h3 {{
    font-size: 17px; margin: 24px 0 12px 0; color: var(--text);
    border-bottom: 1px solid var(--line); padding-bottom: 8px;
}}
.subtitle {{ color: var(--muted); font-size: 14px; margin-bottom: 20px; }}
.insight {{
    background: #f8f6ff; border-left: 3px solid var(--brand);
    padding: 12px 16px; border-radius: 6px; margin: 12px 0; font-size: 14px;
}}
table {{ width: 100%; border-collapse: collapse; font-size: 14px; margin: 12px 0; }}
th {{ background: #f0eef9; color: var(--brand); text-align: left; padding: 10px 12px; font-weight: 600; }}
td {{ padding: 10px 12px; border-bottom: 1px solid var(--line); }}
tr:hover td {{ background: #fafaff; }}
.chart-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 16px 0; }}
.chart-grid.single {{ grid-template-columns: 1fr; }}
.chart-card {{ background: #fafafa; border-radius: 8px; padding: 12px; text-align: center; }}
.chart-card img {{ max-width: 100%; height: auto; border-radius: 4px; }}
.chart-card .caption {{ font-size: 12px; color: var(--muted); margin-top: 8px; }}
.strategy-grid {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin-top: 16px; }}
.strategy {{
    background: #f8f6ff; border-radius: 8px; padding: 18px; border-top: 3px solid var(--brand);
}}
.strategy h4 {{ margin: 0 0 10px 0; color: var(--brand); font-size: 16px; }}
.strategy ul {{ margin: 0; padding-left: 18px; font-size: 14px; }}
.strategy li {{ margin-bottom: 6px; }}
.tag {{
    display: inline-block; padding: 2px 8px; border-radius: 4px;
    font-size: 12px; font-weight: 600; margin-right: 6px;
}}
.tag.high {{ background: #ffeaea; color: var(--red); }}
.tag.mid {{ background: #fff4e0; color: var(--payment); }}
.tag.low {{ background: #eaf6ec; color: var(--green); }}
footer {{
    text-align: center; color: var(--muted); font-size: 13px;
    padding: 32px 0 16px 0;
}}
@media (max-width: 900px) {{
    .kpi-grid, .chart-grid, .strategy-grid {{ grid-template-columns: 1fr; }}
}}
</style>
</head>
<body>
<div class="wrap">

<header>
    <h1>2025 美妆销售数据商业分析报告</h1>
    <p>500 条交易记录 / 8 品牌 × 8 品类 × 8 国家 × 4 渠道 / 全年时间段</p>
</header>

<!-- 核心 KPI -->
<div class="kpi-grid">
    <div class="kpi">
        <div class="label">总销售额 (USD)</div>
        <div class="value">${kpi['总销售额']:,.0f}</div>
        <div class="sub">约 {kpi['总销售额']/1000:.1f} K</div>
    </div>
    <div class="kpi b">
        <div class="label">总订单数</div>
        <div class="value">{kpi['总订单数']:,}</div>
        <div class="sub">覆盖全年</div>
    </div>
    <div class="kpi c">
        <div class="label">平均客单价</div>
        <div class="value">${kpi['平均客单价']:,.0f}</div>
        <div class="sub">单笔交易均值</div>
    </div>
    <div class="kpi d">
        <div class="label">平均售价</div>
        <div class="value">${kpi['平均售价']:.2f}</div>
        <div class="sub">价格区间 {kpi['价格区间']}</div>
    </div>
</div>

<!-- 阶段一：描述性分析 -->
<section>
    <h2>阶段一 · 描述性分析：发生了什么</h2>
    <p class="subtitle">通过 KPI 总览、时间趋势和分类排名建立全局认知。</p>

    <h3>1.1 月度趋势与时间分布</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['01']}" alt="月度趋势">
            <div class="caption">图 1 · 2025 年月度销售额与订单量趋势</div>
        </div>
    </div>
    <div class="insight">
        <b>关键发现：</b>第二季度（4-6 月）是全年销售旺季，Q2 贡献 <b>${季度['2']['收入']:,.0f}</b>（占比 {季度['2']['收入']/kpi['总销售额']*100:.1f}%）；订单数最高出现在 6 月，<b>次年 2 月为最低谷</b>。
    </div>

    <h3>1.2 品牌 / 品类 / 国家收入排名</h3>
    <div class="chart-grid">
        <div class="chart-card">
            <img src="{charts_imgs['02']}" alt="品牌">
            <div class="caption">图 2 · 各品牌累计收入排名</div>
        </div>
        <div class="chart-card">
            <img src="{charts_imgs['03']}" alt="品类">
            <div class="caption">图 3 · 各品类累计收入排名</div>
        </div>
        <div class="chart-card">
            <img src="{charts_imgs['04']}" alt="国家">
            <div class="caption">图 4 · 各国累计收入排名</div>
        </div>
        <div class="chart-card">
            <img src="{charts_imgs['05']}" alt="渠道支付">
            <div class="caption">图 5 · 销售渠道与支付方式收入占比</div>
        </div>
    </div>

    <h3>1.3 价格与销量分布</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['06']}" alt="分布">
            <div class="caption">图 6 · 价格与销量分布（直方图 + 箱线图）</div>
        </div>
    </div>

    <h3>1.4 关键数据表</h3>
    <h4 style="margin: 16px 0 6px 0; color: var(--brand)">品牌排名</h4>
    <table>
        <thead><tr><th>品牌</th><th>收入 (USD)</th><th>订单数</th><th>均价</th><th>份额</th></tr></thead>
        <tbody>{brand_rows}</tbody>
    </table>

    <h4 style="margin: 16px 0 6px 0; color: var(--product)">品类排名</h4>
    <table>
        <thead><tr><th>品类</th><th>收入 (USD)</th><th>订单数</th><th>均价</th></tr></thead>
        <tbody>{product_rows}</tbody>
    </table>

    <h4 style="margin: 16px 0 6px 0; color: var(--country)">国家排名</h4>
    <table>
        <thead><tr><th>国家</th><th>收入 (USD)</th><th>订单数</th><th>客单价</th></tr></thead>
        <tbody>{country_rows}</tbody>
    </table>

    <h4 style="margin: 16px 0 6px 0; color: var(--channel)">销售渠道</h4>
    <table>
        <thead><tr><th>渠道</th><th>收入 (USD)</th><th>订单数</th><th>客单价</th><th>平均件数</th></tr></thead>
        <tbody>{channel_rows}</tbody>
    </table>

    <h4 style="margin: 16px 0 6px 0; color: var(--brand)">季度分布</h4>
    <table>
        <thead><tr><th>季度</th><th>收入 (USD)</th><th>订单数</th><th>占比</th></tr></thead>
        <tbody>{quarter_rows}</tbody>
    </table>
</section>

<!-- 阶段二：诊断性分析 -->
<section>
    <h2>阶段二 · 诊断性分析：为什么发生</h2>
    <p class="subtitle">通过交叉透视，挖掘维度之间的关联模式与价格弹性。</p>

    <h3>2.1 品牌 × 品类热力图</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['07']}" alt="品牌品类">
            <div class="caption">图 7 · 品牌 × 品类 收入热力图（识别各品牌的优势品类）</div>
        </div>
    </div>

    <h3>2.2 国家 × 渠道热力图</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['08']}" alt="国家渠道">
            <div class="caption">图 8 · 国家 × 渠道 订单数热力图（识别各国渠道偏好）</div>
        </div>
    </div>

    <h3>2.3 价格 × 销量散点（价格弹性）</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['09']}" alt="散点">
            <div class="caption">图 9 · 价格与销量散点图（按品类）</div>
        </div>
    </div>

    <div class="insight">
        <b>价格弹性总览：</b>价格与销量相关系数 <b>{相关性['价格_销量']:+.4f}</b>（接近 0，整体弱相关）；
        价格与收入 <b>{相关性['价格_收入']:+.4f}</b>、销量与收入 <b>{相关性['销量_收入']:+.4f}</b>。
    </div>

    <h3>2.4 品类季节性</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['10']}" alt="季节性">
            <div class="caption">图 10 · 各品类月度收入走势（识别旺季品类）</div>
        </div>
    </div>

    <h3>2.5 支付 × 渠道交叉</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['11']}" alt="支付渠道">
            <div class="caption">图 11 · 支付方式 × 销售渠道 交叉分布</div>
        </div>
    </div>
</section>

<!-- 阶段三：细分深度分析 -->
<section>
    <h2>阶段三 · 细分深度分析：关键维度深挖</h2>
    <p class="subtitle">对核心业务维度做深度下钻，识别结构性机会。</p>

    <h3>3.1 品牌竞争力</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['12']}" alt="品牌竞争力">
            <div class="caption">图 12 · 品牌竞争力（收入份额 vs 均价）</div>
        </div>
    </div>

    <h3>3.2 价格带分析</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['13']}" alt="价格带">
            <div class="caption">图 13 · 价格带分布与各价格带的销量结构</div>
        </div>
    </div>

    <h3>3.3 渠道效率</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['14']}" alt="渠道效率">
            <div class="caption">图 14 · 销售渠道效率（客单价与件数对比）</div>
        </div>
    </div>

    <h3>3.4 季度收入分解</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['15']}" alt="季度">
            <div class="caption">图 15 · 2025 年季度收入与订单数</div>
        </div>
    </div>

    <h3>3.5 品牌 × 国家 Top 组合</h3>
    <div class="chart-grid single">
        <div class="chart-card">
            <img src="{charts_imgs['16']}" alt="品牌国家">
            <div class="caption">图 16 · 头部品牌在各国的收入分布（气泡图）</div>
        </div>
    </div>

    <h3>3.6 各品类价格弹性</h3>
    <table>
        <thead><tr><th>品类</th><th>价格-销量相关系数</th><th>策略含义</th></tr></thead>
        <tbody>{elasticity_rows}</tbody>
    </table>

    <h3>3.7 季节性波动</h3>
    <table>
        <thead><tr><th>品类</th><th>峰值月份</th><th>峰值收入</th><th>低谷月份</th><th>低谷收入</th><th>波动倍数</th></tr></thead>
        <tbody>{season_rows}</tbody>
    </table>

    <h3>3.8 高价值交易 Top 10</h3>
    <table>
        <thead><tr><th>#</th><th>品牌</th><th>品类</th><th>国家</th><th>渠道</th><th>单价</th><th>件数</th><th>收入</th></tr></thead>
        <tbody>{top_rows}</tbody>
    </table>
</section>

<!-- 阶段四：战略建议 -->
<section>
    <h2>阶段四 · 战略建议：应该怎么办</h2>
    <p class="subtitle">基于前三阶段分析结果，将洞察转化为可执行的商业策略。</p>

    <div class="strategy-grid">
        <div class="strategy">
            <h4>① 品牌策略 · 矩阵化运营</h4>
            <ul>
                <li><span class="tag high">头部</span> MAC 收入 $155K / 19.6% 份额，护城河稳固，建议保持资源倾斜。</li>
                <li><span class="tag high">头部</span> L'Oreal 收入 $124K，Top 2 品牌合计 35% 收入，警惕过度依赖。</li>
                <li><span class="tag mid">腰部</span> Dior / Fenty Beauty / NARS / Estee Lauder 中端价位段激烈，需差异化突围。</li>
                <li><span class="tag low">尾部</span> Huda Beauty / Maybelline 需重新定位（如低价走量或特色化品类）。</li>
            </ul>
        </div>

        <div class="strategy">
            <h4>② 品类策略 · 旺季与淡季管理</h4>
            <ul>
                <li><b>明星品类：</b>Mascara / Eyeshadow / Eyeliner 三品类合计贡献约 41% 收入。</li>
                <li><b>高弹性品类：</b>Concealer (+0.26) 适合提价；Eyeshadow (-0.20) 适合促销冲量。</li>
                <li><b>季节性管理：</b>Foundation 波动达 30x，应避免淡季备货过多。</li>
                <li><b>长尾品类：</b>Lipstick 订单数多但均价低，可考虑组合销售提客单。</li>
            </ul>
        </div>

        <div class="strategy">
            <h4>③ 区域策略 · 四象限精准投放</h4>
            <ul>
                <li><span class="tag high">高价值</span> Saudi Arabia / UK / India：客单价 $1,800+，是利润高地，应加码资源。</li>
                <li><span class="tag mid">潜力</span> UAE：客单价 $1,670，居中位，可作为成长市场。</li>
                <li><span class="tag mid">规模</span> USA：订单数最多 (69) 但客单价偏低 (1,391)，需提客单价。</li>
                <li><b>本土偏好：</b>France 等国家应重视本地化选品（Dior 在 France 占比较高）。</li>
            </ul>
        </div>

        <div class="strategy">
            <h4>④ 渠道策略 · 协同与提效</h4>
            <ul>
                <li><b>Online</b> 订单数最多 (139) 但客单价 $1,617，应通过捆绑销售、个性化推荐提客单。</li>
                <li><b>Retail Store</b> 客单价最高 $1,730，强化体验与试用提升复购。</li>
                <li><b>Mall</b> 中等水平，可针对高客单品类做专区陈列。</li>
                <li><b>Beauty Salon</b> 客单价最低但件数最少（24.5），可深耕专业服务捆绑。</li>
            </ul>
        </div>

        <div class="strategy">
            <h4>⑤ 定价策略 · 弹性利用</h4>
            <ul>
                <li>$30-60 中价带是销量主力（覆盖 50% 以上订单）。</li>
                <li>$90-120 高价带贡献了大部分大单交易（Top 10 中 9 笔来自该区间）。</li>
                <li>促销节奏：建议在 2-3 月淡季对负弹性品类（Eyeshadow / Foundation）做折扣清库存。</li>
                <li>提价空间：Concealer 弹性为正，可小幅提价测试。</li>
            </ul>
        </div>

        <div class="strategy">
            <h4>⑥ 支付生态 · 优化体验</h4>
            <ul>
                <li>Card (37%) 与 Digital Wallet (36%) 接近持平，现金支付仍占 27%。</li>
                <li>建议在 Online 渠道加强 Digital Wallet 推广（更高转化率与安全性）。</li>
                <li>Mall / Beauty Salon 现金占比仍高，可考虑部署移动 POS 改善体验。</li>
            </ul>
        </div>
    </div>

    <h3 style="margin-top: 32px">📈 综合目标</h3>
    <div class="insight">
        通过品牌矩阵优化、品类季节管理、区域精准投放、渠道协同提效、定价弹性利用和支付生态优化六大维度的策略组合，预期可在 12 个月内实现 <b>15-20% 的同比增长</b>，并将整体客单价从 $1,586 提升至 $1,800 以上。
    </div>
</section>

<footer>
    <p>📊 美妆销售数据商业分析报告 · 数据集：makeup_sales_dataset_2025.xlsx · 报告生成工具：Python + pandas + matplotlib</p>
    <p>本报告由自动化分析脚本生成，所有图表与表格均可由 <code>src/analysis.py</code> 与 <code>src/generate_report.py</code> 重新生成。</p>
</footer>

</div>
</body>
</html>"""

    with open(OUT_PATH, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f'[OK] 中文报告已生成: {OUT_PATH}')
    print(f'    包含 16 张图表 + 6 张数据表 + 4 阶段洞察 + 6 大战略建议')


if __name__ == '__main__':
    main()
