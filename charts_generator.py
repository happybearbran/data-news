"""
供应链气候报告图表生成器
复现《供应链的气候账单》报告中的17张图表
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd
import os

# ============ 全局配置 ============
# 设置中文字体
plt.rcParams['font.sans-serif'] = ['WenQuanYi Micro Hei', 'WenQuanYi Zen Hei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['font.size'] = 10

# 配色方案
COLORS = {
    'primary_green': '#A8D5BA',      # 浅绿色
    'primary_blue': '#5BA3C6',       # 蓝色
    'dark_blue': '#2B5C7A',          # 深蓝色
    'light_blue': '#7FBFDF',         # 浅蓝色
    'cyan': '#4ABFBF',               # 青色
    'teal': '#3A8A8A',               # 青绿色
    'purple': '#8B7BB5',             # 紫色
    'light_purple': '#C5B8D9',       # 浅紫色
    'navy': '#2B4B6F',               # 深蓝
}

# 创建输出目录
OUTPUT_DIR = './output_charts'
os.makedirs(OUTPUT_DIR, exist_ok=True)


def save_chart(fig, filename):
    """保存图表"""
    filepath = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print(f"✓ 已保存: {filename}")


# ============ 图表1: 全球分行业供应链直接损失占比及变动 ============
def chart_01_industry_loss_ratio():
    """全球分行业供应链直接损失占比及变动"""
    
    industries = ['金融业', '旅游业', '建筑业', '零售业', '能源', '农业', '制造业', '物流运输']
    loss_ratio = [1.2, 4.6, 2.5, 2.8, 4.5, 15.0, 3.2, 8.0]  # 占总损失比例(%)
    output_drop = [3.5, 12.0, 6.0, 9.0, 11.9, 17.5, 19.9, 27.5]  # 产出下降率(%)
    
    fig, ax = plt.subplots(figsize=(10, 7))
    
    y_pos = np.arange(len(industries))
    height = 0.35
    
    bars1 = ax.barh(y_pos - height/2, loss_ratio, height, 
                    label='占总损失比例（%）', color=COLORS['primary_green'])
    bars2 = ax.barh(y_pos + height/2, output_drop, height, 
                    label='产出下降率（%）', color=COLORS['primary_blue'])
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(industries)
    ax.set_xlabel('')
    ax.set_title('全球分行业供应链直接损失占比及变动', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='lower right')
    
    # 添加数值标签
    for bar, val in zip(bars1, loss_ratio):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, 
                f'{val}%', va='center', fontsize=9)
    for bar, val in zip(bars2, output_drop):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2, 
                f'{val}%', va='center', fontsize=9)
    
    ax.set_xlim(0, 32)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    save_chart(fig, '01_industry_loss_ratio.png')


# ============ 图表2: 2020-2024全球极端气候供应链直接/间接损失 ============
def chart_02_global_loss_trend():
    """2020-2024全球极端气候供应链直接/间接损失"""
    
    years = [2020, 2021, 2022, 2023, 2024]
    direct_loss = [520, 600, 680, 750, 830]  # 直接经济损失（亿美元）
    indirect_loss = [480, 550, 620, 690, 760]  # 间接经济损失（亿美元）
    total_loss = [1000, 1150, 1300, 1440, 1590]  # 总损失（亿美元）
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    ax.plot(years, direct_loss, 'o-', color=COLORS['primary_green'], 
            linewidth=2, markersize=8, label='直接经济损失')
    ax.plot(years, indirect_loss, 'o-', color=COLORS['cyan'], 
            linewidth=2, markersize=8, label='间接经济损失')
    ax.plot(years, total_loss, 'o-', color=COLORS['primary_blue'], 
            linewidth=2, markersize=8, label='总损失')
    
    # 添加数值标签
    for i, (y, d, ind, t) in enumerate(zip(years, direct_loss, indirect_loss, total_loss)):
        ax.annotate(f'{d}亿美元', (y, d), textcoords="offset points", 
                   xytext=(0, 10), ha='center', fontsize=9)
        ax.annotate(f'{ind}亿美元', (y, ind), textcoords="offset points", 
                   xytext=(0, -15), ha='center', fontsize=9)
        ax.annotate(f'{t}亿美元', (y, t), textcoords="offset points", 
                   xytext=(0, 10), ha='center', fontsize=9, fontweight='bold')
    
    ax.set_xlabel('')
    ax.set_ylabel('')
    ax.set_title('2020-2024全球极端气候供应链直接/间接损失', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper left')
    ax.set_ylim(0, 1800)
    ax.set_xticks(years)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    save_chart(fig, '02_global_loss_trend.png')


# ============ 图表3: 全球分灾害类型平均年发生次数 ============
def chart_03_disaster_frequency():
    """全球分灾害类型平均年发生次数"""
    
    disasters = ['洪涝', '干旱', '风暴（台风/飓风）', '极端高温', '暴雪冰冻']
    frequency = [1280, 950, 820, 730, 480]  # 平均年发生次数（起）
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars = ax.bar(disasters, frequency, color=COLORS['primary_green'], 
                  edgecolor='white', linewidth=0.5)
    
    # 添加数值标签
    for bar, val in zip(bars, frequency):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 20, 
                f'{val}起', ha='center', fontsize=10, fontweight='bold')
    
    ax.set_ylabel('')
    ax.set_title('全球分灾害类型平均年发生次数', fontsize=14, fontweight='bold', pad=15)
    ax.set_ylim(0, 1400)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # 添加图例
    ax.legend([mpatches.Patch(color=COLORS['primary_green'])], ['平均年发生次数（起）'], 
              loc='upper right')
    
    save_chart(fig, '03_disaster_frequency.png')


# ============ 图表4&5: 中国四大经济区供应链气候损失 ============
def chart_04_china_regional_loss():
    """中国四大经济区供应链气候损失"""
    
    regions = ['长三角', '珠三角', '环渤海', '中西部']
    direct = [1050, 920, 680, 530]  # 直接损失（亿元）
    indirect = [980, 850, 620, 480]  # 间接损失（亿元）
    total = [2030, 1770, 1300, 1010]  # 总损失（亿元）
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    x = np.arange(len(regions))
    width = 0.25
    
    bars1 = ax.bar(x - width, direct, width, label='直接损失', 
                   color=COLORS['primary_blue'])
    bars2 = ax.bar(x, indirect, width, label='间接损失', 
                   color=COLORS['light_blue'])
    bars3 = ax.bar(x + width, total, width, label='总损失', 
                   color=COLORS['dark_blue'])
    
    # 添加数值标签
    for bars, values in [(bars1, direct), (bars2, indirect), (bars3, total)]:
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 30, 
                    f'{val}亿元', ha='center', fontsize=8, rotation=0)
    
    ax.set_xticks(x)
    ax.set_xticklabels(regions)
    ax.set_ylabel('')
    ax.set_title('中国四大经济区供应链气候损失', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper right')
    ax.set_ylim(0, 2200)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    save_chart(fig, '04_china_regional_loss.png')


# ============ 图表6: 中国四大经济区供应链气候主要灾害类型及损失占比 ============
def chart_06_china_disaster_types():
    """中国四大经济区供应链气候主要灾害类型及损失占比 - 树状图样式"""
    
    data = [
        ('长三角', 32.1, '台风、洪涝'),
        ('珠三角', 28.0, '台风、高温'),
        ('环渤海', 20.5, '暴雪、高温'),
        ('中西部', 16.0, '干旱、洪涝'),
    ]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    
    colors = [COLORS['light_blue'], COLORS['primary_blue'], 
              COLORS['dark_blue'], COLORS['teal']]
    
    y_positions = [75, 55, 35, 15]
    
    for i, (region, pct, disaster) in enumerate(data):
        # 绘制矩形背景
        rect = FancyBboxPatch((5, y_positions[i]-8), 90, 15, 
                               boxstyle="round,pad=0.02", 
                               facecolor=colors[i], alpha=0.6,
                               edgecolor='white', linewidth=2)
        ax.add_patch(rect)
        
        # 添加文字
        ax.text(10, y_positions[i], region, fontsize=14, fontweight='bold', 
                va='center', color='black')
        ax.text(50, y_positions[i], f'{pct}%', fontsize=14, fontweight='bold', 
                va='center', ha='center', color='black')
        ax.text(90, y_positions[i], disaster, fontsize=12, 
                va='center', ha='right', color='black')
    
    ax.set_title('中国四大经济区供应链气候主要灾害类型及损失占比', 
                 fontsize=14, fontweight='bold', pad=15)
    
    save_chart(fig, '06_china_disaster_types.png')


# ============ 图表7: 全球分行业供应链直接损失 ============
def chart_07_industry_direct_loss():
    """全球分行业供应链直接损失"""
    
    industries = ['金融业', '旅游业', '建筑业', '零售业', '能源', '农业', '制造业', '物流运输']
    loss = [55, 73, 95, 143, 190, 278, 318, 438]  # 损失规模（亿美元）
    
    fig, ax = plt.subplots(figsize=(10, 7))
    
    bars = ax.barh(industries, loss, color=COLORS['primary_green'], 
                   edgecolor='white', linewidth=0.5)
    
    # 添加数值标签
    for bar, val in zip(bars, loss):
        ax.text(bar.get_width() + 5, bar.get_y() + bar.get_height()/2, 
                f'{val}亿美元', va='center', fontsize=10)
    
    ax.set_xlabel('')
    ax.set_title('全球分行业供应链直接损失', fontsize=14, fontweight='bold', pad=15)
    ax.set_xlim(0, 500)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # 添加图例
    ax.legend([mpatches.Patch(color=COLORS['primary_green'])], ['损失规模'], 
              loc='lower right')
    
    save_chart(fig, '07_industry_direct_loss.png')


# ============ 图表8: 中国主要城市港口停运损失 ============
def chart_08_port_shutdown_loss():
    """中国主要城市港口停运损失"""
    
    years = ['2022年损失', '2023年损失', '2024年损失']
    
    data = {
        '宁波-舟山': [35, 40, 45],
        '上海': [49, 55, 61],
        '深圳': [56, 63, 70],
        '青岛': [68, 75, 82],
        '广州': [None, None, None]  # 广州数据在图中不明显
    }
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = [COLORS['dark_blue'], COLORS['primary_blue'], 
              COLORS['light_blue'], COLORS['cyan'], COLORS['teal']]
    
    for i, (city, values) in enumerate(list(data.items())[:4]):
        ax.plot(years, values, 'o-', color=colors[i], linewidth=2, 
                markersize=8, label=city)
        # 添加数值标签
        for j, val in enumerate(values):
            ax.annotate(f'{val}亿元', (years[j], val), 
                       textcoords="offset points", xytext=(0, 8), 
                       ha='center', fontsize=9)
    
    ax.set_ylabel('')
    ax.set_title('中国主要城市港口停运损失', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper left')
    ax.set_ylim(0, 90)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    save_chart(fig, '08_port_shutdown_loss.png')


# ============ 图表9: 中国物流行业气候延误成本 ============
def chart_09_logistics_delay_cost():
    """中国物流行业气候延误成本"""
    
    years = [2020, 2021, 2022, 2023, 2024]
    
    highway = [280, 320, 380, 450, 520]  # 公路运输延误成本（亿元）
    air = [60, 75, 90, 110, 135]  # 航空货运延误成本（亿元）
    port = [110, 140, 175, 210, 245]  # 港口停运成本（亿元）
    cold_chain = [60, 75, 90, 110, 135]  # 冷链损耗成本（亿元）
    total = [510, 590, 695, 820, 955]  # 总延误成本（亿元）
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # 绘制堆叠柱状图
    x = np.arange(len(years))
    width = 0.6
    
    ax.bar(x, highway, width, label='公路运输延误成本（亿元）', 
           color=COLORS['primary_green'])
    ax.bar(x, air, width, bottom=highway, label='航空货运延误成本（亿元）', 
           color=COLORS['primary_blue'])
    ax.bar(x, port, width, bottom=np.array(highway)+np.array(air), 
           label='港口停运成本（亿元）', color=COLORS['dark_blue'])
    ax.bar(x, cold_chain, width, bottom=np.array(highway)+np.array(air)+np.array(port), 
           label='冷链损耗成本（亿元）', color=COLORS['cyan'])
    
    # 添加折线图表示总额
    ax.plot(x, total, 'o-', color=COLORS['navy'], linewidth=2, 
            markersize=8, label='总延误成本（亿元）')
    
    # 添加数值标签
    for i, t in enumerate(total):
        ax.annotate(f'{t}亿元', (i, t), textcoords="offset points", 
                   xytext=(0, 10), ha='center', fontsize=9, fontweight='bold')
    
    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.set_ylabel('')
    ax.set_title('中国物流行业气候延误成本', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper left', fontsize=8)
    ax.set_ylim(0, 1100)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    save_chart(fig, '09_logistics_delay_cost.png')


# ============ 图表10: 半导体行业气候相关停工事件统计及经济损失 ============
def chart_10_semiconductor_events():
    """半导体行业气候相关停工事件统计及经济损失 - 表格样式"""
    
    data = [
        ('美国德州', '3.68亿美元', '三星、恩智浦'),
        ('马来西亚', '2.1亿美元', '半导体封装厂'),
        ('日本东北', '1.8亿美元', '索尼、铠侠、瑞萨电子'),
        ('中国台湾', '0.9亿美元', '华邦电'),
        ('越南北部', '1.5亿美元', '鸿海、三星电子'),
        ('日本石川县', '1.2亿美元', '东芝、环球晶'),
    ]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis('off')
    
    colors = [COLORS['light_purple'], 'white', COLORS['light_purple'], 
              'white', COLORS['light_purple'], 'white']
    
    y_positions = np.linspace(0.85, 0.15, len(data))
    
    for i, (region, loss, companies) in enumerate(data):
        # 背景色
        rect = plt.Rectangle((0.05, y_positions[i]-0.05), 0.9, 0.1, 
                             facecolor=colors[i], alpha=0.5,
                             transform=ax.transAxes)
        ax.add_patch(rect)
        
        # 文字
        ax.text(0.1, y_positions[i], region, fontsize=12, 
                transform=ax.transAxes, va='center')
        ax.text(0.4, y_positions[i], loss, fontsize=12, 
                transform=ax.transAxes, va='center', ha='center')
        ax.text(0.75, y_positions[i], companies, fontsize=11, 
                transform=ax.transAxes, va='center', ha='center')
    
    ax.set_title('半导体行业气候相关停工事件统计及经济损失', 
                 fontsize=14, fontweight='bold', pad=15)
    
    save_chart(fig, '10_semiconductor_events.png')


# ============ 图表11: 能源行业气候影响量化数据 ============
def chart_11_energy_impact():
    """能源行业气候影响量化数据"""
    
    categories = ['水电', '火电', '风电', '光伏', '油气开采']
    capacity_drop = [15, 8, 12, 5, 18]  # 产能下降率（%）
    cost_increase = [20, 12, 8, 3, 22]  # 运营成本增加比例（%）
    interruptions = [72, 35, 48, 22, 30]  # 供应链中断次数（起）
    recovery_days = [20, 5, 8, 3, 12]  # 恢复周期（天）
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(categories))
    
    ax.plot(x, capacity_drop, 'o-', color=COLORS['primary_green'], 
            linewidth=2, markersize=8, label='产能下降率（%）')
    ax.plot(x, cost_increase, 'o-', color=COLORS['light_blue'], 
            linewidth=2, markersize=8, label='运营成本增加比例（%）')
    ax.plot(x, interruptions, 'o-', color=COLORS['primary_blue'], 
            linewidth=2, markersize=8, label='供应链中断次数（起）')
    ax.plot(x, recovery_days, 'o-', color=COLORS['dark_blue'], 
            linewidth=2, markersize=8, label='恢复周期（天）')
    
    # 添加数值标签
    for i in range(len(categories)):
        ax.annotate(f'{capacity_drop[i]}%', (i, capacity_drop[i]), 
                   textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8)
        ax.annotate(f'{interruptions[i]}起', (i, interruptions[i]), 
                   textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8)
        ax.annotate(f'{recovery_days[i]}天', (i, recovery_days[i]), 
                   textcoords="offset points", xytext=(0, -12), ha='center', fontsize=8)
    
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel('')
    ax.set_title('能源行业气候影响量化数据', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper right', fontsize=9)
    ax.set_ylim(0, 80)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    save_chart(fig, '11_energy_impact.png')


# ============ 图表12: 零售业供应链气候影响指标 ============
def chart_12_retail_impact():
    """零售业供应链气候影响指标"""
    
    years = [2020, 2021, 2022, 2023, 2024]
    
    inventory_days = [1.8, 2.5, 3.2, 4.1, 5.2]  # 库存周转天数增加（天）
    breach_rate = [3.5, 5.2, 7.8, 9.5, 12.2]  # 订单违约率（%）
    cold_chain_loss = [5.2, 7.8, 10.5, 12.3, 15.1]  # 冷链损耗率（%）
    transport_cost = [12, 18, 25, 32, 38]  # 跨区域调运成本涨幅（%）
    return_rate = [5, 4.6, 5.7, 6.8, 5.2]  # 退货率上升（%）- 注意Y轴反向
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    # 注意：图中Y轴是反向的（数值越大越往下）
    ax.plot(years, inventory_days, 'o-', color=COLORS['primary_green'], 
            linewidth=2, markersize=8, label='库存周转天数增加（天）')
    ax.plot(years, breach_rate, 'o-', color=COLORS['light_blue'], 
            linewidth=2, markersize=8, label='订单违约率（%）')
    ax.plot(years, cold_chain_loss, 'o-', color=COLORS['cyan'], 
            linewidth=2, markersize=8, label='冷链损耗率（%）')
    ax.plot(years, transport_cost, 'o-', color=COLORS['dark_blue'], 
            linewidth=2, markersize=8, label='跨区域调运成本涨幅（%）')
    ax.plot(years, return_rate, 'o-', color=COLORS['navy'], 
            linewidth=2, markersize=8, label='退货率上升（%）')
    
    # 添加数值标签
    for i, y in enumerate(years):
        ax.annotate(f'{inventory_days[i]}天', (y, inventory_days[i]), 
                   textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8)
        ax.annotate(f'{breach_rate[i]}%', (y, breach_rate[i]), 
                   textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8)
        ax.annotate(f'{transport_cost[i]}%', (y, transport_cost[i]), 
                   textcoords="offset points", xytext=(0, 8), ha='center', fontsize=8)
    
    ax.set_ylabel('')
    ax.set_title('零售业供应链气候影响指标', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper left', fontsize=8)
    ax.set_ylim(0, 40)
    ax.invert_yaxis()  # Y轴反向
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    save_chart(fig, '12_retail_impact.png')


# ============ 图表13: 中国农业主产区气候减产数据 ============
def chart_13_agriculture_loss():
    """中国农业主产区气候减产数据"""
    
    regions = ['山东蔬菜', '河南小麦', '黑龙江玉米', '云南蔬菜、水果', '四川水稻']
    yield_drop = [25, 18, 12, 30, 15]  # 减产率（%）
    economic_loss = [180, 150, 110, 95, 85]  # 直接经济损失（亿元）
    
    fig, ax = plt.subplots(figsize=(12, 7))
    
    x = np.arange(len(regions))
    width = 0.4
    
    # 上半部分：减产率
    ax2 = ax.twinx()
    bars1 = ax.bar(x, yield_drop, width, color=COLORS['primary_green'], 
                   label='减产率（%）')
    
    # 下半部分：经济损失（使用负值来显示在下方）
    bars2 = ax2.bar(x, [-v for v in economic_loss], width, 
                    color=COLORS['primary_blue'], label='直接经济损失（亿元）')
    
    # 添加数值标签
    for i, (yd, el) in enumerate(zip(yield_drop, economic_loss)):
        ax.text(i, yd + 1, f'{yd}%', ha='center', fontsize=10, fontweight='bold')
        ax2.text(i, -el - 10, f'{el}亿元', ha='center', fontsize=10, fontweight='bold')
    
    ax.set_xticks(x)
    ax.set_xticklabels(regions, rotation=15, ha='right')
    ax.set_ylabel('')
    ax.set_title('中国农业主产区气候减产数据', fontsize=14, fontweight='bold', pad=15)
    ax.set_ylim(0, 40)
    ax2.set_ylim(-220, 0)
    ax.spines['top'].set_visible(False)
    
    # 合并图例
    handles1, labels1 = ax.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(handles1 + handles2, labels1 + labels2, loc='upper right')
    
    save_chart(fig, '13_agriculture_loss.png')


# ============ 图表14: 农业供应链农产品及其影响地区 ============
def chart_14_agriculture_products():
    """农业供应链农产品及其影响地区 - 桑基图样式"""
    
    data = [
        ('橄榄油', '6%', '欧洲'),
        ('洋葱', '4%', '印度'),
        ('土豆', '8%', '印度'),
        ('卷心菜', '3%', '韩国'),
        ('蔬菜', '7%', '美国加州、亚利桑那州'),
        ('蔬菜', '9%', '加纳、科特迪瓦'),
        ('蔬菜', '9%', '中国山东、河北'),
        ('可可', '9%', ''),
    ]
    
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis('off')
    
    colors = [COLORS['light_purple'], COLORS['light_blue'], 
              COLORS['primary_blue'], COLORS['cyan'], 
              COLORS['teal'], COLORS['dark_blue'],
              COLORS['navy'], COLORS['purple']]
    
    y_positions = np.linspace(0.9, 0.1, len(data))
    
    for i, (product, pct, region) in enumerate(data):
        # 左侧产品
        rect = FancyBboxPatch((0.05, y_positions[i]-0.03), 0.15, 0.06, 
                               boxstyle="round,pad=0.01", 
                               facecolor=colors[i], alpha=0.6,
                               transform=ax.transAxes)
        ax.add_patch(rect)
        ax.text(0.125, y_positions[i], product, fontsize=11, 
                transform=ax.transAxes, va='center', ha='center')
        
        # 中间比例
        ax.text(0.4, y_positions[i], pct, fontsize=11, 
                transform=ax.transAxes, va='center', ha='center')
        
        # 右侧地区
        if region:
            ax.text(0.75, y_positions[i], region, fontsize=10, 
                    transform=ax.transAxes, va='center', ha='center')
    
    ax.set_title('农业供应链农产品及其影响地区', 
                 fontsize=14, fontweight='bold', pad=15)
    
    save_chart(fig, '14_agriculture_products.png')


# ============ 图表15: 中小企业与大型企业供应链抗灾能力对比 ============
def chart_15_enterprise_comparison():
    """中小企业与大型企业供应链抗灾能力对比"""
    
    metrics = ['中断恢复周期（天）', '风险防控预算占比（%）', '定制化预警覆盖率（%）', 
               '库存周转率提升（个）', '客户流失率（%）']
    
    sme = [11, 3.2, 18, 8, 12]  # 中小企业
    large = [4, 8.5, 65, 20, 5]  # 大型企业
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(metrics))
    
    ax.plot(x, sme, 'o-', color=COLORS['primary_green'], 
            linewidth=2, markersize=10, label='中小企业')
    ax.plot(x, large, 'o-', color=COLORS['primary_blue'], 
            linewidth=2, markersize=10, label='大型企业')
    
    # 添加数值标签
    for i in range(len(metrics)):
        ax.annotate(f'{sme[i]}', (i, sme[i]), textcoords="offset points", 
                   xytext=(0, 10), ha='center', fontsize=10, fontweight='bold')
        ax.annotate(f'{large[i]}', (i, large[i]), textcoords="offset points", 
                   xytext=(0, -15), ha='center', fontsize=10, fontweight='bold')
    
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, rotation=15, ha='right')
    ax.set_ylabel('')
    ax.set_title('中小企业与大型企业供应链抗灾能力对比', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper right')
    ax.set_ylim(0, 70)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    # 添加右侧Y轴
    ax2 = ax.twinx()
    ax2.set_ylim(0, 70)
    ax2.set_ylabel('')
    
    save_chart(fig, '15_enterprise_comparison.png')


# ============ 图表16: 供应链风险应对投资数据 ============
def chart_16_investment_data():
    """供应链风险应对投资数据"""
    
    categories = ['替代供应商网络', '仓库智能管理', '可持续物流', 
                  '气象预警系统', '数字化转型', 'AI与机器学习']
    invest_2020 = [75, 52, 68, 35, 95, 120]  # 2020年投资（亿美元）
    invest_2024 = [172, 121, 156, 85, 218, 286]  # 2024年投资（亿美元）
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    y_pos = np.arange(len(categories))
    height = 0.35
    
    bars1 = ax.barh(y_pos - height/2, invest_2020, height, 
                    color=COLORS['primary_blue'], label='2020年')
    bars2 = ax.barh(y_pos + height/2, invest_2024, height, 
                    color=COLORS['primary_green'], label='2024年')
    
    # 添加数值标签
    for bar, val in zip(bars1, invest_2020):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2, 
                f'{val}亿美元', va='center', fontsize=9)
    for bar, val in zip(bars2, invest_2024):
        ax.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2, 
                f'{val}亿美元', va='center', fontsize=9)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(categories)
    ax.set_xlabel('')
    ax.set_title('供应链风险应对投资数据', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='lower right')
    ax.set_xlim(0, 320)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    save_chart(fig, '16_investment_data.png')


# ============ 图表17: 全球分区域供应链气候损失数据 ============
def chart_17_global_regional_loss():
    """全球分区域供应链气候损失数据"""
    
    regions = ['北美', '欧洲', '亚洲', '非洲', '南美', '大洋洲']
    direct_loss = [292, 182.5, 219, 21.9, 14.6, 7.3]  # 2024年直接损失（亿美元）
    indirect_loss = [310, 205, 248, None, None, None]  # 间接损失（亿美元）
    gdp_ratio = [42, 38, 55, 63, 49, 41]  # 损失占区域GDP比重（%）- 实际是小数点
    sme_ratio = [0.23, 0.32, 0.25, 0.32, 0.25, 0.25]  # 中小企业受损占比（%）
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    x = np.arange(len(regions))
    width = 0.2
    
    # 堆叠柱状图：直接损失 + 间接损失
    bars1 = ax.bar(x, direct_loss, width*2, color=COLORS['primary_green'], 
                   label='2024年直接损失（亿美元）')
    
    # 只为有数据的添加间接损失
    indirect_values = [310, 205, 248, 0, 0, 0]
    bars2 = ax.bar(x, indirect_values, width*2, bottom=direct_loss, 
                   color=COLORS['light_blue'], label='间接损失（亿美元）')
    
    # 添加GDP比重和中小企业占比的小方块
    for i in range(len(regions)):
        total = direct_loss[i] + indirect_values[i]
        # GDP比重
        ax.bar(x[i], gdp_ratio[i], width*0.8, bottom=total, 
               color=COLORS['dark_blue'], alpha=0.8)
        # 中小企业占比
        ax.bar(x[i], 20, width*0.8, bottom=total + gdp_ratio[i], 
               color=COLORS['navy'], alpha=0.8)
    
    # 添加数值标签
    for i, (d, ind) in enumerate(zip(direct_loss, indirect_values)):
        ax.text(i, d/2, f'{d}亿美元', ha='center', va='center', 
                fontsize=9, color='black', fontweight='bold')
        if ind > 0:
            ax.text(i, d + ind/2, f'{ind}亿美元', ha='center', va='center', 
                    fontsize=9, color='black')
    
    ax.set_xticks(x)
    ax.set_xticklabels(regions)
    ax.set_ylabel('')
    ax.set_title('全球分区域供应链气候损失数据', fontsize=14, fontweight='bold', pad=15)
    ax.legend(loc='upper right', fontsize=9)
    ax.set_ylim(0, 700)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # 添加次要图例
    ax.legend([
        mpatches.Patch(color=COLORS['primary_green']), 
        mpatches.Patch(color=COLORS['light_blue']),
        mpatches.Patch(color=COLORS['dark_blue']),
        mpatches.Patch(color=COLORS['navy'])
    ], [
        '2024年直接损失（亿美元）', 
        '间接损失（亿美元）',
        '损失占区域GDP比重（%）',
        '中小企业受损占比（%）'
    ], loc='upper right', fontsize=8)
    
    save_chart(fig, '17_global_regional_loss.png')


# ============ 主函数 ============
def generate_all_charts():
    """生成所有图表"""
    print("=" * 60)
    print("开始生成供应链气候报告图表...")
    print("=" * 60)
    
    chart_01_industry_loss_ratio()
    chart_02_global_loss_trend()
    chart_03_disaster_frequency()
    chart_04_china_regional_loss()
    chart_06_china_disaster_types()
    chart_07_industry_direct_loss()
    chart_08_port_shutdown_loss()
    chart_09_logistics_delay_cost()
    chart_10_semiconductor_events()
    chart_11_energy_impact()
    chart_12_retail_impact()
    chart_13_agriculture_loss()
    chart_14_agriculture_products()
    chart_15_enterprise_comparison()
    chart_16_investment_data()
    chart_17_global_regional_loss()
    
    print("\n" + "=" * 60)
    print(f"所有图表生成完成！共16张图表")
    print(f"输出目录: {os.path.abspath(OUTPUT_DIR)}")
    print("=" * 60)


if __name__ == "__main__":
    generate_all_charts()
