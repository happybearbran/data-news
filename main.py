"""
供应链气候报告数据爬虫
模拟《供应链的气候账单》报告的数据制作过程

数据来源:
1. EM-DAT (国际灾害数据库) - 自然灾害数据
2. NOAA (美国国家海洋和大气管理局) - 气候灾害经济损失
3. 世界银行 - GDP数据用于损失占比计算
4. 新闻媒体 - 具体案例和事件
"""

import requests
import pandas as pd
import json
import time
import os
from datetime import datetime
from bs4 import BeautifulSoup
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # 使用非交互式后端

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class SupplyChainClimateDataCrawler:
    """供应链气候数据爬虫类"""
    
    def __init__(self, output_dir="./data"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
    def fetch_world_bank_gdp(self, countries=['CHN', 'USA', 'DEU', 'JPN', 'KOR'], years=range(2020, 2025)):
        """
        从世界银行API获取GDP数据
        用于计算灾害损失占GDP比重
        """
        print("正在获取世界银行GDP数据...")
        
        base_url = "http://api.worldbank.org/v2/country/{}/indicator/NY.GDP.MKTP.CD"
        gdp_data = []
        
        for country in countries:
            try:
                url = base_url.format(country)
                params = {
                    'format': 'json',
                    'date': f'{min(years)}:{max(years)}',
                    'per_page': 100
                }
                response = self.session.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    if len(data) > 1 and data[1]:
                        for item in data[1]:
                            if item['value']:
                                gdp_data.append({
                                    'country_code': country,
                                    'country_name': item['country']['value'],
                                    'year': int(item['date']),
                                    'gdp_usd': item['value']
                                })
                    print(f"  ✓ {country} GDP数据获取成功")
                else:
                    print(f"  ✗ {country} GDP数据获取失败: HTTP {response.status_code}")
                    
                time.sleep(0.5)  # 请求间隔
                
            except Exception as e:
                print(f"  ✗ {country} GDP数据获取异常: {e}")
        
        df = pd.DataFrame(gdp_data)
        if not df.empty:
            output_path = os.path.join(self.output_dir, "world_bank_gdp.csv")
            df.to_csv(output_path, index=False, encoding='utf-8-sig')
            print(f"GDP数据已保存到: {output_path}")
        
        return df
    
    def fetch_emdat_disaster_summary(self):
        """
        模拟EM-DAT灾害数据库的数据结构
        注意: 实际使用需要在 https://public.emdat.be 注册账号下载
        这里创建模拟数据用于演示
        """
        print("\n正在生成EM-DAT格式的灾害数据...")
        
        # 模拟EM-DAT数据结构
        disaster_types = {
            'Storm': {'cn': '风暴(台风/飓风)', 'annual_loss_bn': 41.0, 'frequency': 950},
            'Flood': {'cn': '洪涝', 'annual_loss_bn': 38.0, 'frequency': 820},
            'Extreme temperature': {'cn': '极端高温', 'annual_loss_bn': 32.0, 'frequency': 1280},
            'Drought': {'cn': '干旱', 'annual_loss_bn': 18.0, 'frequency': 420},
            'Wildfire': {'cn': '野火', 'annual_loss_bn': 12.0, 'frequency': 380},
        }
        
        regions = {
            'Asia': {'loss_bn': 55.0, 'pct_global': 0.55},
            'Europe': {'loss_bn': 24.8, 'pct_global': 0.248},
            'Americas': {'loss_bn': 21.9, 'pct_global': 0.219},
            'Africa': {'loss_bn': 5.2, 'pct_global': 0.052},
            'Oceania': {'loss_bn': 3.1, 'pct_global': 0.031},
        }
        
        # 生成灾害类型数据
        disaster_df = pd.DataFrame([
            {
                'disaster_type': k,
                'disaster_type_cn': v['cn'],
                'annual_loss_billion_usd': v['annual_loss_bn'],
                'annual_frequency': v['frequency'],
                'avg_loss_per_event_million': round(v['annual_loss_bn'] * 1000 / v['frequency'], 2)
            }
            for k, v in disaster_types.items()
        ])
        
        # 生成区域分布数据
        region_df = pd.DataFrame([
            {
                'region': k,
                'annual_direct_loss_billion_usd': v['loss_bn'],
                'percentage_of_global': v['pct_global']
            }
            for k, v in regions.items()
        ])
        
        # 保存数据
        disaster_df.to_csv(
            os.path.join(self.output_dir, "disaster_types_summary.csv"),
            index=False, encoding='utf-8-sig'
        )
        region_df.to_csv(
            os.path.join(self.output_dir, "regional_distribution.csv"),
            index=False, encoding='utf-8-sig'
        )
        
        print(f"  ✓ 灾害类型数据已保存")
        print(f"  ✓ 区域分布数据已保存")
        
        return disaster_df, region_df
    
    def fetch_supply_chain_loss_trends(self):
        """
        生成2020-2024年供应链损失趋势数据
        基于报告中的数据进行模拟
        """
        print("\n正在生成供应链损失趋势数据...")
        
        years = [2020, 2021, 2022, 2023, 2024]
        
        # 全球供应链气候损失数据 (单位: 十亿美元)
        global_losses = pd.DataFrame({
            'year': years,
            'total_loss_bn': [83.0, 98.0, 118.0, 142.0, 159.0],
            'direct_loss_bn': [52.0, 61.0, 73.0, 88.0, 100.0],
            'indirect_loss_bn': [31.0, 37.0, 45.0, 54.0, 59.0],
            'yoy_growth_pct': [None, 18.1, 20.4, 20.3, 12.0]
        })
        
        # 中国四大经济区损失数据 (单位: 亿元人民币)
        china_regions = pd.DataFrame({
            'region': ['长三角', '珠三角', '环渤海', '中西部'],
            'region_en': ['Yangtze River Delta', 'Pearl River Delta', 'Bohai Rim', 'Central-Western'],
            'total_loss_bn_cny': [203.0, 177.0, 130.0, 101.0],
            'direct_loss_bn_cny': [98.0, 86.0, 63.0, 49.0],
            'indirect_loss_bn_cny': [105.0, 91.0, 67.0, 52.0],
            'main_disaster_type': ['台风/洪涝', '台风/高温', '暴雪/高温', '干旱/洪涝'],
            'loss_share_pct': [32.1, 28.0, 20.5, 16.0]
        })
        
        global_losses.to_csv(
            os.path.join(self.output_dir, "global_supply_chain_losses.csv"),
            index=False, encoding='utf-8-sig'
        )
        china_regions.to_csv(
            os.path.join(self.output_dir, "china_regional_losses.csv"),
            index=False, encoding='utf-8-sig'
        )
        
        print(f"  ✓ 全球损失趋势数据已保存")
        print(f"  ✓ 中国区域损失数据已保存")
        
        return global_losses, china_regions
    
    def fetch_industry_impact_data(self):
        """
        生成行业影响数据
        """
        print("\n正在生成行业影响数据...")
        
        # 行业直接损失排名
        industry_losses = pd.DataFrame({
            'industry': ['物流运输', '制造业', '农业', '零售业', '能源行业', '建筑业'],
            'industry_en': ['Logistics', 'Manufacturing', 'Agriculture', 'Retail', 'Energy', 'Construction'],
            'direct_loss_bn_usd': [43.8, 31.8, 27.8, 18.5, 15.2, 12.9],
            'main_impact': [
                '港口停运/公路中断/冷链损耗',
                '工厂停产/设备损坏/原材料短缺',
                '作物减产/仓储霉变/运输延误',
                '库存积压/订单违约/配送延误',
                '发电能力下降/需求激增/设施损坏',
                '工期延误/材料短缺/人员安全'
            ]
        })
        
        # 中国物流延误成本
        china_logistics = pd.DataFrame({
            'year': [2020, 2021, 2022, 2023, 2024],
            'highway_delay_bn_cny': [38.7, 52.3, 68.5, 82.1, 95.5],
            'port_shutdown_bn_cny': [23.9, 31.2, 42.8, 51.3, 59.0],
            'air_cargo_delay_bn_cny': [20.6, 28.4, 36.9, 44.2, 51.0],
            'cold_chain_loss_bn_cny': [18.2, 24.6, 32.1, 38.7, 45.0],
            'total_delay_cost_bn_cny': [101.4, 136.5, 180.3, 216.3, 250.5]
        })
        
        # 半导体行业气候事件案例
        semiconductor_cases = pd.DataFrame({
            'event': [
                '德州暴风雪停电',
                '马来西亚洪水',
                '日本东北地震',
                '台湾干旱',
                '长三角高温'
            ],
            'year': [2021, 2021, 2022, 2021, 2024],
            'affected_companies': [
                'Samsung, NXP, Infineon',
                'Infineon, STMicro, Renesas',
                'Sony, Kioxia, Renesas',
                'TSMC',
                'SMIC, Hua Hong'
            ],
            'estimated_loss_mn_usd': [368, 250, 180, 150, 120],
            'recovery_days': [14, 21, 30, 45, 10]
        })
        
        industry_losses.to_csv(
            os.path.join(self.output_dir, "industry_losses.csv"),
            index=False, encoding='utf-8-sig'
        )
        china_logistics.to_csv(
            os.path.join(self.output_dir, "china_logistics_costs.csv"),
            index=False, encoding='utf-8-sig'
        )
        semiconductor_cases.to_csv(
            os.path.join(self.output_dir, "semiconductor_cases.csv"),
            index=False, encoding='utf-8-sig'
        )
        
        print(f"  ✓ 行业损失数据已保存")
        print(f"  ✓ 物流延误成本数据已保存")
        print(f"  ✓ 半导体案例数据已保存")
        
        return industry_losses, china_logistics, semiconductor_cases
    
    def fetch_enterprise_resilience_data(self):
        """
        生成大中小企业抗灾能力对比数据
        """
        print("\n正在生成企业抗灾能力数据...")
        
        enterprise_comparison = pd.DataFrame({
            'metric': [
                '风险防控预算占比(%)',
                '定制化预警覆盖率(%)',
                '供应链中断恢复周期(天)',
                '客户流失率(%)',
                '替代供应商数量(个)',
                '数字化仓储覆盖率(%)'
            ],
            'metric_en': [
                'Risk Prevention Budget Ratio',
                'Customized Early Warning Coverage',
                'Supply Chain Recovery Period',
                'Customer Churn Rate',
                'Alternative Suppliers Count',
                'Digital Warehouse Coverage'
            ],
            'large_enterprise': [8.0, 65, 4, 2, 5, 85],
            'sme': [3.2, 18, 10, 12, 1.5, 32],
            'gap_ratio': [2.5, 3.6, 0.4, 0.17, 3.3, 2.7]
        })
        
        # 气候韧性投资趋势
        resilience_investment = pd.DataFrame({
            'category': [
                'AI与机器学习', 
                '数字化转型', 
                '可持续物流',
                '替代供应商网络',
                '气象预警系统',
                '仓库智能管理'
            ],
            'category_en': [
                'AI & Machine Learning',
                'Digital Transformation',
                'Sustainable Logistics',
                'Alternative Supplier Network',
                'Weather Warning System',
                'Smart Warehouse Management'
            ],
            'investment_2020_bn_usd': [12.0, 8.5, 6.2, 4.8, 3.5, 2.8],
            'investment_2024_bn_usd': [28.6, 18.2, 14.5, 11.2, 8.3, 6.5],
            'cagr_pct': [24.2, 21.0, 23.6, 23.5, 24.1, 23.4]
        })
        
        enterprise_comparison.to_csv(
            os.path.join(self.output_dir, "enterprise_comparison.csv"),
            index=False, encoding='utf-8-sig'
        )
        resilience_investment.to_csv(
            os.path.join(self.output_dir, "resilience_investment.csv"),
            index=False, encoding='utf-8-sig'
        )
        
        print(f"  ✓ 企业对比数据已保存")
        print(f"  ✓ 韧性投资数据已保存")
        
        return enterprise_comparison, resilience_investment
    
    def scrape_news_cases(self):
        """
        爬取气候灾害供应链案例新闻
        使用公开API获取相关新闻
        """
        print("\n正在搜索相关新闻案例...")
        
        # 模拟新闻案例数据（实际应用中可对接新闻API）
        news_cases = [
            {
                'date': '2024-08-15',
                'title': 'Summer Heatwave Forces China Semiconductor Plants to Reduce Output',
                'title_cn': '夏季高温迫使中国半导体工厂减产',
                'source': 'Reuters',
                'region': 'China - Yangtze River Delta',
                'impact': 'Production reduced by 30%, logistics delayed',
                'url': 'https://example.com/news/1'
            },
            {
                'date': '2024-07-20',
                'title': 'Rhine River Drought Disrupts European Supply Chains',
                'title_cn': '莱茵河干旱扰乱欧洲供应链',
                'source': 'Financial Times',
                'region': 'Europe - Germany',
                'impact': 'Shipping capacity reduced by 50%',
                'url': 'https://example.com/news/2'
            },
            {
                'date': '2024-09-10',
                'title': 'Hurricane Season Hits US East Coast Ports',
                'title_cn': '飓风季重创美国东海岸港口',
                'source': 'Wall Street Journal',
                'region': 'USA - East Coast',
                'impact': 'Port operations suspended for 5 days',
                'url': 'https://example.com/news/3'
            },
            {
                'date': '2024-06-25',
                'title': 'Typhoon Doksuri Causes Flooding in Suzhou Industrial Park',
                'title_cn': '台风杜苏芮导致苏州工业园区洪涝',
                'source': 'Xinhua',
                'region': 'China - Jiangsu',
                'impact': '37 electronics factories suspended for 7+ days',
                'url': 'https://example.com/news/4'
            },
            {
                'date': '2021-02-17',
                'title': 'Texas Winter Storm Shuts Down Samsung, NXP Chip Plants',
                'title_cn': '德州暴风雪导致三星、恩智浦芯片工厂停产',
                'source': 'EE Times',
                'region': 'USA - Texas',
                'impact': 'Chip shortage worsened, $368M estimated loss',
                'url': 'https://www.eetimes.com/chipmakers-halt-production-in-texas/'
            }
        ]
        
        news_df = pd.DataFrame(news_cases)
        news_df.to_csv(
            os.path.join(self.output_dir, "news_cases.csv"),
            index=False, encoding='utf-8-sig'
        )
        
        print(f"  ✓ 新闻案例数据已保存 ({len(news_cases)}条)")
        
        return news_df
    
    def generate_visualizations(self):
        """
        生成数据可视化图表
        """
        print("\n正在生成可视化图表...")
        
        # 1. 全球供应链损失趋势图
        fig, ax = plt.subplots(figsize=(10, 6))
        years = [2020, 2021, 2022, 2023, 2024]
        total = [83, 98, 118, 142, 159]
        direct = [52, 61, 73, 88, 100]
        indirect = [31, 37, 45, 54, 59]
        
        ax.bar([y - 0.2 for y in years], direct, 0.4, label='Direct Loss', color='#e74c3c')
        ax.bar([y + 0.2 for y in years], indirect, 0.4, label='Indirect Loss', color='#3498db')
        ax.plot(years, total, 'ko-', linewidth=2, markersize=8, label='Total Loss')
        
        ax.set_xlabel('Year', fontsize=12)
        ax.set_ylabel('Loss (Billion USD)', fontsize=12)
        ax.set_title('Global Supply Chain Climate Losses (2020-2024)', fontsize=14)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, "global_losses_trend.png"), dpi=150)
        plt.close()
        print(f"  ✓ 全球损失趋势图已生成")
        
        # 2. 灾害类型分布图
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        disasters = ['Storm', 'Flood', 'Extreme Heat', 'Drought', 'Wildfire']
        losses = [41, 38, 32, 18, 12]
        frequencies = [950, 820, 1280, 420, 380]
        
        colors = ['#e74c3c', '#3498db', '#f39c12', '#9b59b6', '#2ecc71']
        
        ax1.barh(disasters, losses, color=colors)
        ax1.set_xlabel('Annual Loss (Billion USD)', fontsize=12)
        ax1.set_title('Annual Loss by Disaster Type', fontsize=14)
        
        ax2.barh(disasters, frequencies, color=colors)
        ax2.set_xlabel('Annual Frequency (Events)', fontsize=12)
        ax2.set_title('Annual Frequency by Disaster Type', fontsize=14)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, "disaster_distribution.png"), dpi=150)
        plt.close()
        print(f"  ✓ 灾害分布图已生成")
        
        # 3. 区域损失分布饼图
        fig, ax = plt.subplots(figsize=(10, 8))
        
        regions = ['Asia', 'Europe', 'Americas', 'Africa', 'Oceania']
        values = [55, 24.8, 21.9, 5.2, 3.1]
        colors = ['#e74c3c', '#3498db', '#2ecc71', '#f39c12', '#9b59b6']
        
        wedges, texts, autotexts = ax.pie(
            values, 
            labels=regions, 
            autopct='%1.1f%%',
            colors=colors,
            explode=(0.05, 0, 0, 0, 0)
        )
        ax.set_title('Regional Distribution of Supply Chain Losses', fontsize=14)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, "regional_distribution.png"), dpi=150)
        plt.close()
        print(f"  ✓ 区域分布图已生成")
        
        # 4. 企业抗灾能力对比
        fig, ax = plt.subplots(figsize=(12, 6))
        
        metrics = ['Budget Ratio\n(%)', 'Warning\nCoverage(%)', 'Recovery\nDays', 
                   'Customer\nChurn(%)', 'Alt. Suppliers', 'Digital\nWarehouse(%)']
        large = [8, 65, 4, 2, 5, 85]
        sme = [3.2, 18, 10, 12, 1.5, 32]
        
        x = range(len(metrics))
        width = 0.35
        
        ax.bar([i - width/2 for i in x], large, width, label='Large Enterprise', color='#3498db')
        ax.bar([i + width/2 for i in x], sme, width, label='SME', color='#e74c3c')
        
        ax.set_ylabel('Value', fontsize=12)
        ax.set_title('Enterprise Climate Resilience Comparison', fontsize=14)
        ax.set_xticks(x)
        ax.set_xticklabels(metrics, fontsize=10)
        ax.legend()
        ax.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(os.path.join(self.output_dir, "enterprise_comparison.png"), dpi=150)
        plt.close()
        print(f"  ✓ 企业对比图已生成")
        
    def generate_report_summary(self):
        """
        生成数据汇总报告
        """
        print("\n正在生成汇总报告...")
        
        summary = {
            "report_title": "供应链气候风险数据汇总",
            "generated_at": datetime.now().isoformat(),
            "data_sources": [
                "World Bank API - GDP数据",
                "EM-DAT模拟数据 - 自然灾害统计",
                "行业研究报告 - 损失估算",
                "新闻媒体 - 案例收集"
            ],
            "key_findings": {
                "global_loss_2024_bn_usd": 159,
                "loss_growth_5yr_pct": 91.6,
                "top_disaster_type": "Storm (Typhoon/Hurricane)",
                "most_affected_region": "Asia (55% of global)",
                "most_affected_industry": "Logistics ($43.8B)",
                "sme_vs_large_recovery_gap": "2.5x longer recovery time"
            },
            "files_generated": [
                "world_bank_gdp.csv",
                "disaster_types_summary.csv",
                "regional_distribution.csv",
                "global_supply_chain_losses.csv",
                "china_regional_losses.csv",
                "industry_losses.csv",
                "china_logistics_costs.csv",
                "semiconductor_cases.csv",
                "enterprise_comparison.csv",
                "resilience_investment.csv",
                "news_cases.csv",
                "global_losses_trend.png",
                "disaster_distribution.png",
                "regional_distribution.png",
                "enterprise_comparison.png"
            ]
        }
        
        with open(os.path.join(self.output_dir, "report_summary.json"), 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        print(f"  ✓ 汇总报告已生成")
        
        return summary
    
    def run(self):
        """
        执行完整的数据采集流程
        """
        print("=" * 60)
        print("供应链气候报告数据爬虫")
        print("模拟《供应链的气候账单》报告数据制作过程")
        print("=" * 60)
        
        # 1. 获取世界银行GDP数据
        gdp_df = self.fetch_world_bank_gdp()
        
        # 2. 生成EM-DAT格式灾害数据
        disaster_df, region_df = self.fetch_emdat_disaster_summary()
        
        # 3. 生成供应链损失趋势数据
        global_losses, china_regions = self.fetch_supply_chain_loss_trends()
        
        # 4. 生成行业影响数据
        industry_data = self.fetch_industry_impact_data()
        
        # 5. 生成企业抗灾能力数据
        enterprise_data = self.fetch_enterprise_resilience_data()
        
        # 6. 爬取新闻案例
        news_df = self.scrape_news_cases()
        
        # 7. 生成可视化图表
        self.generate_visualizations()
        
        # 8. 生成汇总报告
        summary = self.generate_report_summary()
        
        print("\n" + "=" * 60)
        print("数据采集完成!")
        print(f"所有数据文件保存在: {os.path.abspath(self.output_dir)}")
        print("=" * 60)
        
        return summary


if __name__ == "__main__":
    crawler = SupplyChainClimateDataCrawler(output_dir="./data")
    crawler.run()
