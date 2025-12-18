"""
数据可视化模块
生成《供应链的气候账单》报告风格的图表
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.sankey import Sankey
import os

# 配置matplotlib
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['font.size'] = 11
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12


class ReportVisualizer:
    """报告可视化生成器"""
    
    def __init__(self, output_dir="./visualizations"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 定义配色方案
        self.colors = {
            'primary': '#2E86AB',      # 蓝色
            'secondary': '#A23B72',    # 紫红色
            'accent': '#F18F01',       # 橙色
            'success': '#C73E1D',      # 红色
            'warning': '#3B1F2B',      # 深色
            'light': '#E8E8E8',        # 浅灰
            'palette': ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B', 
                       '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8']
        }
    
    def create_loss_trend_chart(self, data=None):
        """
        创建全球供应链损失趋势图
        """
        if data is None:
            data = {
                'year': [2020, 2021, 2022, 2023, 2024],
                'total': [83, 98, 118, 142, 159],
                'direct': [52, 61, 73, 88, 100],
                'indirect': [31, 37, 45, 54, 59]
            }
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(data['year']))
        width = 0.35
        
        # 堆叠柱状图
        bars1 = ax.bar(x, data['direct'], width, label='Direct Loss', 
                       color=self.colors['primary'], edgecolor='white', linewidth=0.5)
        bars2 = ax.bar(x, data['indirect'], width, bottom=data['direct'],
                       label='Indirect Loss', color=self.colors['secondary'], 
                       edgecolor='white', linewidth=0.5)
        
        # 添加总额折线
        ax.plot(x, data['total'], 'o-', color=self.colors['accent'], 
                linewidth=3, markersize=10, label='Total Loss', zorder=5)
        
        # 添加数值标签
        for i, (d, ind, t) in enumerate(zip(data['direct'], data['indirect'], data['total'])):
            ax.annotate(f'${t}B', (i, t + 5), ha='center', fontweight='bold', fontsize=11)
        
        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('Loss (Billion USD)', fontsize=12, fontweight='bold')
        ax.set_title('Global Supply Chain Climate Losses (2020-2024)\n全球供应链气候损失趋势', 
                     fontsize=14, fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(data['year'])
        ax.legend(loc='upper left', framealpha=0.9)
        ax.set_ylim(0, 180)
        
        # 添加增长率标注
        for i in range(1, len(data['year'])):
            growth = (data['total'][i] - data['total'][i-1]) / data['total'][i-1] * 100
            ax.annotate(f'+{growth:.1f}%', (i-0.5, (data['total'][i] + data['total'][i-1])/2),
                       fontsize=9, color='gray', style='italic')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "01_loss_trend.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 损失趋势图已保存: {output_path}")
        
        return output_path
    
    def create_disaster_type_comparison(self):
        """
        创建灾害类型对比图（损失vs频率）
        """
        data = {
            'type': ['Storm\n风暴', 'Flood\n洪涝', 'Extreme Heat\n极端高温', 
                    'Drought\n干旱', 'Wildfire\n野火'],
            'loss': [41, 38, 32, 18, 12],
            'frequency': [950, 820, 1280, 420, 380]
        }
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = self.colors['palette'][:5]
        
        # 左图：损失金额
        y_pos = np.arange(len(data['type']))
        bars1 = ax1.barh(y_pos, data['loss'], color=colors, edgecolor='white', linewidth=0.5)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels(data['type'])
        ax1.set_xlabel('Annual Loss (Billion USD)', fontweight='bold')
        ax1.set_title('Economic Loss by Disaster Type\n各类灾害年度经济损失', fontweight='bold')
        
        # 添加数值标签
        for i, v in enumerate(data['loss']):
            ax1.text(v + 0.5, i, f'${v}B', va='center', fontweight='bold')
        
        # 右图：发生频率
        bars2 = ax2.barh(y_pos, data['frequency'], color=colors, edgecolor='white', linewidth=0.5)
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels(data['type'])
        ax2.set_xlabel('Annual Frequency (Events)', fontweight='bold')
        ax2.set_title('Frequency by Disaster Type\n各类灾害年度发生频次', fontweight='bold')
        
        for i, v in enumerate(data['frequency']):
            ax2.text(v + 20, i, str(v), va='center', fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "02_disaster_comparison.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 灾害类型对比图已保存: {output_path}")
        
        return output_path
    
    def create_regional_distribution(self):
        """
        创建区域分布图
        """
        data = {
            'region': ['Asia\n亚洲', 'Europe\n欧洲', 'Americas\n美洲', 
                      'Africa\n非洲', 'Oceania\n大洋洲'],
            'loss': [55, 24.8, 21.9, 5.2, 3.1],
            'pct': [0.55, 0.248, 0.219, 0.052, 0.031]
        }
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = self.colors['palette'][:5]
        
        # 左图：饼图
        explode = (0.05, 0, 0, 0, 0)
        wedges, texts, autotexts = ax1.pie(
            data['loss'], 
            labels=data['region'],
            autopct='%1.1f%%',
            colors=colors,
            explode=explode,
            shadow=True,
            startangle=90
        )
        ax1.set_title('Regional Distribution of Losses\n区域损失分布', fontweight='bold')
        
        # 右图：柱状图
        y_pos = np.arange(len(data['region']))
        bars = ax2.barh(y_pos, data['loss'], color=colors, edgecolor='white', linewidth=0.5)
        ax2.set_yticks(y_pos)
        ax2.set_yticklabels(data['region'])
        ax2.set_xlabel('Annual Direct Loss (Billion USD)', fontweight='bold')
        ax2.set_title('Regional Loss Amount\n区域损失金额', fontweight='bold')
        
        for i, (v, p) in enumerate(zip(data['loss'], data['pct'])):
            ax2.text(v + 0.5, i, f'${v}B ({p*100:.1f}%)', va='center', fontweight='bold')
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "03_regional_distribution.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 区域分布图已保存: {output_path}")
        
        return output_path
    
    def create_china_regional_chart(self):
        """
        创建中国四大经济区损失图
        """
        data = {
            'region': ['Yangtze Delta\n长三角', 'Pearl Delta\n珠三角', 
                      'Bohai Rim\n环渤海', 'Central-West\n中西部'],
            'total': [203, 177, 130, 101],
            'direct': [98, 86, 63, 49],
            'indirect': [105, 91, 67, 52],
            'disaster': ['Typhoon/Flood', 'Typhoon/Heat', 'Snow/Heat', 'Drought/Flood'],
            'pct': [32.1, 28.0, 20.5, 16.0]
        }
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(data['region']))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, data['direct'], width, label='Direct Loss 直接损失',
                       color=self.colors['primary'], edgecolor='white')
        bars2 = ax.bar(x + width/2, data['indirect'], width, label='Indirect Loss 间接损失',
                       color=self.colors['secondary'], edgecolor='white')
        
        ax.set_xlabel('Economic Region', fontweight='bold')
        ax.set_ylabel('Loss (Billion CNY)', fontweight='bold')
        ax.set_title('China Regional Supply Chain Losses\n中国四大经济区供应链损失 (单位:亿元)', 
                     fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(data['region'])
        ax.legend(loc='upper right')
        
        # 添加总额和灾害类型标注
        for i, (t, d) in enumerate(zip(data['total'], data['disaster'])):
            ax.annotate(f'Total: ¥{t}B\n{d}', (i, max(data['direct'][i], data['indirect'][i]) + 8),
                       ha='center', fontsize=9, fontweight='bold')
        
        ax.set_ylim(0, 140)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "04_china_regional.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 中国区域损失图已保存: {output_path}")
        
        return output_path
    
    def create_industry_impact_chart(self):
        """
        创建行业影响图
        """
        data = {
            'industry': ['Logistics\n物流运输', 'Manufacturing\n制造业', 
                        'Agriculture\n农业', 'Retail\n零售业', 
                        'Energy\n能源行业', 'Construction\n建筑业'],
            'loss': [43.8, 31.8, 27.8, 18.5, 15.2, 12.9]
        }
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        colors = [self.colors['palette'][i % len(self.colors['palette'])] 
                  for i in range(len(data['industry']))]
        
        y_pos = np.arange(len(data['industry']))
        bars = ax.barh(y_pos, data['loss'], color=colors, edgecolor='white', linewidth=0.5)
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(data['industry'])
        ax.set_xlabel('Annual Direct Loss (Billion USD)', fontweight='bold')
        ax.set_title('Industry Impact by Climate Disasters\n各行业气候灾害直接损失', 
                     fontweight='bold', pad=20)
        
        # 添加数值标签
        for i, v in enumerate(data['loss']):
            ax.text(v + 0.5, i, f'${v}B', va='center', fontweight='bold', fontsize=11)
        
        ax.set_xlim(0, 55)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "05_industry_impact.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 行业影响图已保存: {output_path}")
        
        return output_path
    
    def create_enterprise_comparison_radar(self):
        """
        创建大中小企业抗灾能力雷达图
        """
        categories = ['Budget\nRatio', 'Warning\nCoverage', 'Recovery\nSpeed',
                     'Customer\nRetention', 'Supplier\nNetwork', 'Digital\nCapability']
        
        # 数据标准化到0-100
        large_enterprise = [80, 65, 90, 98, 83, 85]  # 大企业
        sme = [32, 18, 40, 88, 25, 32]  # 中小企业
        
        fig, ax = plt.subplots(figsize=(10, 10), subplot_kw=dict(polar=True))
        
        # 计算角度
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        
        # 闭合图形
        large_enterprise += large_enterprise[:1]
        sme += sme[:1]
        angles += angles[:1]
        
        # 绘制雷达图
        ax.plot(angles, large_enterprise, 'o-', linewidth=2, label='Large Enterprise 大企业',
                color=self.colors['primary'], markersize=8)
        ax.fill(angles, large_enterprise, alpha=0.25, color=self.colors['primary'])
        
        ax.plot(angles, sme, 'o-', linewidth=2, label='SME 中小企业',
                color=self.colors['secondary'], markersize=8)
        ax.fill(angles, sme, alpha=0.25, color=self.colors['secondary'])
        
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(categories, fontsize=11)
        ax.set_ylim(0, 100)
        ax.set_title('Enterprise Climate Resilience Comparison\n企业气候韧性对比', 
                     fontweight='bold', pad=30, fontsize=14)
        ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.0))
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "06_enterprise_radar.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 企业对比雷达图已保存: {output_path}")
        
        return output_path
    
    def create_investment_trend_chart(self):
        """
        创建气候韧性投资趋势图
        """
        data = {
            'category': ['AI/ML', 'Digital\nTransform', 'Sustainable\nLogistics',
                        'Supplier\nNetwork', 'Weather\nWarning', 'Smart\nWarehouse'],
            '2020': [12.0, 8.5, 6.2, 4.8, 3.5, 2.8],
            '2024': [28.6, 18.2, 14.5, 11.2, 8.3, 6.5]
        }
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        x = np.arange(len(data['category']))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, data['2020'], width, label='2020',
                       color=self.colors['light'], edgecolor='gray')
        bars2 = ax.bar(x + width/2, data['2024'], width, label='2024',
                       color=self.colors['primary'], edgecolor='white')
        
        ax.set_xlabel('Investment Category', fontweight='bold')
        ax.set_ylabel('Investment (Billion USD)', fontweight='bold')
        ax.set_title('Climate Resilience Investment Growth (2020-2024)\n气候韧性投资增长', 
                     fontweight='bold', pad=20)
        ax.set_xticks(x)
        ax.set_xticklabels(data['category'])
        ax.legend()
        
        # 添加增长率
        for i, (v20, v24) in enumerate(zip(data['2020'], data['2024'])):
            growth = (v24 - v20) / v20 * 100
            ax.annotate(f'+{growth:.0f}%', (i + width/2, v24 + 0.5), 
                       ha='center', fontsize=9, color='green', fontweight='bold')
        
        ax.set_ylim(0, 35)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "07_investment_trend.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 投资趋势图已保存: {output_path}")
        
        return output_path
    
    def create_logistics_cost_chart(self):
        """
        创建中国物流延误成本图
        """
        data = {
            'year': [2020, 2021, 2022, 2023, 2024],
            'highway': [38.7, 52.3, 68.5, 82.1, 95.5],
            'port': [23.9, 31.2, 42.8, 51.3, 59.0],
            'air': [20.6, 28.4, 36.9, 44.2, 51.0],
            'cold_chain': [18.2, 24.6, 32.1, 38.7, 45.0]
        }
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        # 堆叠面积图
        ax.stackplot(data['year'], 
                     data['highway'], data['port'], data['air'], data['cold_chain'],
                     labels=['Highway 公路', 'Port 港口', 'Air Cargo 航空', 'Cold Chain 冷链'],
                     colors=[self.colors['primary'], self.colors['secondary'], 
                            self.colors['accent'], self.colors['success']],
                     alpha=0.8)
        
        ax.set_xlabel('Year', fontweight='bold')
        ax.set_ylabel('Delay Cost (Billion CNY)', fontweight='bold')
        ax.set_title('China Logistics Delay Cost by Category\n中国物流延误成本构成 (单位:亿元)', 
                     fontweight='bold', pad=20)
        ax.legend(loc='upper left')
        ax.set_xlim(2020, 2024)
        
        # 添加总计标注
        totals = [sum(x) for x in zip(data['highway'], data['port'], data['air'], data['cold_chain'])]
        for i, (year, total) in enumerate(zip(data['year'], totals)):
            ax.annotate(f'¥{total:.0f}B', (year, total + 5), ha='center', 
                       fontweight='bold', fontsize=10)
        
        plt.tight_layout()
        output_path = os.path.join(self.output_dir, "08_logistics_cost.png")
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        print(f"  ✓ 物流成本图已保存: {output_path}")
        
        return output_path
    
    def generate_all_charts(self):
        """
        生成所有图表
        """
        print("=" * 60)
        print("正在生成报告图表...")
        print("=" * 60)
        
        charts = []
        
        charts.append(self.create_loss_trend_chart())
        charts.append(self.create_disaster_type_comparison())
        charts.append(self.create_regional_distribution())
        charts.append(self.create_china_regional_chart())
        charts.append(self.create_industry_impact_chart())
        charts.append(self.create_enterprise_comparison_radar())
        charts.append(self.create_investment_trend_chart())
        charts.append(self.create_logistics_cost_chart())
        
        print("\n" + "=" * 60)
        print(f"图表生成完成! 共 {len(charts)} 张图表")
        print(f"保存目录: {os.path.abspath(self.output_dir)}")
        print("=" * 60)
        
        return charts


if __name__ == "__main__":
    visualizer = ReportVisualizer(output_dir="./visualizations")
    visualizer.generate_all_charts()
