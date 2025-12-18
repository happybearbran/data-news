"""
数据API接口模块
整合多个公开数据源的API接口
"""

import requests
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import time


class DataAPIClient:
    """数据API客户端"""
    
    def __init__(self, output_dir="./data/api"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SupplyChainClimateResearch/1.0'
        })
    
    # ========== 世界银行API ==========
    
    def get_world_bank_indicator(self, indicator, countries, start_year=2018, end_year=2024):
        """
        获取世界银行指标数据
        
        常用指标:
        - NY.GDP.MKTP.CD: GDP (current US$)
        - NY.GDP.MKTP.KD.ZG: GDP growth (annual %)
        - NV.IND.TOTL.ZS: Industry value added (% of GDP)
        - TM.VAL.MRCH.CD.WT: Merchandise imports (current US$)
        - TX.VAL.MRCH.CD.WT: Merchandise exports (current US$)
        """
        print(f"正在获取世界银行指标: {indicator}")
        
        base_url = "http://api.worldbank.org/v2/country/{}/indicator/{}"
        all_data = []
        
        for country in countries:
            url = base_url.format(country, indicator)
            params = {
                'format': 'json',
                'date': f'{start_year}:{end_year}',
                'per_page': 100
            }
            
            try:
                response = self.session.get(url, params=params, timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    if len(data) > 1 and data[1]:
                        for item in data[1]:
                            if item['value'] is not None:
                                all_data.append({
                                    'country_code': country,
                                    'country_name': item['country']['value'],
                                    'indicator': indicator,
                                    'indicator_name': item['indicator']['value'],
                                    'year': int(item['date']),
                                    'value': item['value']
                                })
                    print(f"  ✓ {country}: {len([d for d in all_data if d['country_code']==country])} 条记录")
                time.sleep(0.3)
            except Exception as e:
                print(f"  ✗ {country}: {e}")
        
        return pd.DataFrame(all_data)
    
    def get_gdp_data(self, countries=['CHN', 'USA', 'DEU', 'JPN', 'KOR', 'IND', 'GBR', 'FRA']):
        """获取GDP数据"""
        return self.get_world_bank_indicator('NY.GDP.MKTP.CD', countries)
    
    def get_trade_data(self, countries=['CHN', 'USA', 'DEU', 'JPN', 'KOR']):
        """获取贸易数据"""
        imports_df = self.get_world_bank_indicator('TM.VAL.MRCH.CD.WT', countries)
        exports_df = self.get_world_bank_indicator('TX.VAL.MRCH.CD.WT', countries)
        return imports_df, exports_df
    
    # ========== NOAA气候数据API ==========
    
    def get_noaa_climate_data(self, dataset_id='GHCND', station_id=None, 
                              start_date=None, end_date=None, api_token=None):
        """
        获取NOAA气候数据
        需要先在 https://www.ncdc.noaa.gov/cdo-web/token 申请API token
        
        数据集:
        - GHCND: Global Historical Climatology Network - Daily
        - GSOM: Global Summary of the Month
        - GSOY: Global Summary of the Year
        """
        if not api_token:
            print("警告: 未提供NOAA API token，使用模拟数据")
            return self._mock_noaa_data()
        
        base_url = "https://www.ncei.noaa.gov/cdo-web/api/v2/data"
        
        headers = {
            'token': api_token
        }
        
        params = {
            'datasetid': dataset_id,
            'limit': 1000
        }
        
        if station_id:
            params['stationid'] = station_id
        if start_date:
            params['startdate'] = start_date
        if end_date:
            params['enddate'] = end_date
        
        try:
            response = self.session.get(base_url, headers=headers, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return pd.DataFrame(data.get('results', []))
            else:
                print(f"NOAA API请求失败: HTTP {response.status_code}")
                return pd.DataFrame()
        except Exception as e:
            print(f"NOAA API异常: {e}")
            return pd.DataFrame()
    
    def _mock_noaa_data(self):
        """模拟NOAA数据"""
        return pd.DataFrame({
            'station': ['GHCND:USW00094728'] * 5,
            'date': pd.date_range('2024-01-01', periods=5, freq='M'),
            'datatype': ['TAVG'] * 5,
            'value': [35, 42, 55, 68, 75],  # 华氏温度
            'attributes': ['H'] * 5
        })
    
    # ========== 开放数据API ==========
    
    def get_open_meteo_data(self, latitude, longitude, start_date, end_date):
        """
        获取Open-Meteo天气数据（免费，无需API key）
        """
        print(f"正在获取Open-Meteo天气数据 ({latitude}, {longitude})")
        
        base_url = "https://archive-api.open-meteo.com/v1/archive"
        
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'start_date': start_date,
            'end_date': end_date,
            'daily': 'temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max',
            'timezone': 'auto'
        }
        
        try:
            response = self.session.get(base_url, params=params, timeout=30)
            if response.status_code == 200:
                data = response.json()
                daily = data.get('daily', {})
                
                df = pd.DataFrame({
                    'date': daily.get('time', []),
                    'temp_max': daily.get('temperature_2m_max', []),
                    'temp_min': daily.get('temperature_2m_min', []),
                    'precipitation': daily.get('precipitation_sum', []),
                    'wind_speed_max': daily.get('windspeed_10m_max', [])
                })
                
                print(f"  ✓ 获取到 {len(df)} 天的数据")
                return df
            else:
                print(f"  ✗ 请求失败: HTTP {response.status_code}")
                return pd.DataFrame()
        except Exception as e:
            print(f"  ✗ 请求异常: {e}")
            return pd.DataFrame()
    
    def get_weather_for_supply_chain_hubs(self, start_date='2024-01-01', end_date='2024-12-31'):
        """
        获取主要供应链枢纽城市的天气数据
        """
        hubs = {
            'Shanghai': (31.2304, 121.4737),
            'Shenzhen': (22.5431, 114.0579),
            'Singapore': (1.3521, 103.8198),
            'Rotterdam': (51.9244, 4.4777),
            'Los_Angeles': (34.0522, -118.2437),
            'Houston': (29.7604, -95.3698),
        }
        
        all_data = []
        
        for city, (lat, lon) in hubs.items():
            print(f"\n正在获取 {city} 的天气数据...")
            df = self.get_open_meteo_data(lat, lon, start_date, end_date)
            if not df.empty:
                df['city'] = city
                df['latitude'] = lat
                df['longitude'] = lon
                all_data.append(df)
            time.sleep(1)  # 请求间隔
        
        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            output_path = os.path.join(self.output_dir, "supply_chain_hub_weather.csv")
            combined_df.to_csv(output_path, index=False)
            print(f"\n✓ 天气数据已保存: {output_path}")
            return combined_df
        
        return pd.DataFrame()
    
    # ========== 港口数据API ==========
    
    def get_port_congestion_index(self):
        """
        生成模拟的港口拥堵指数数据
        （实际应用中可对接Marine Traffic API或类似服务）
        """
        print("\n正在生成港口拥堵指数数据...")
        
        ports = [
            ('Shanghai', 'China', 'CNSHA'),
            ('Shenzhen', 'China', 'CNSZX'),
            ('Singapore', 'Singapore', 'SGSIN'),
            ('Rotterdam', 'Netherlands', 'NLRTM'),
            ('Los Angeles', 'USA', 'USLAX'),
            ('Long Beach', 'USA', 'USLGB'),
            ('Hamburg', 'Germany', 'DEHAM'),
            ('Busan', 'South Korea', 'KRPUS'),
        ]
        
        import random
        random.seed(42)
        
        data = []
        dates = pd.date_range('2024-01-01', '2024-12-31', freq='W')
        
        for port_name, country, code in ports:
            base_index = random.uniform(40, 70)
            for date in dates:
                # 模拟季节性波动
                seasonal = 10 * np.sin(2 * np.pi * date.dayofyear / 365)
                # 模拟随机波动
                random_var = random.uniform(-5, 5)
                
                index = base_index + seasonal + random_var
                index = max(20, min(100, index))  # 限制在20-100之间
                
                data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'port_name': port_name,
                    'country': country,
                    'port_code': code,
                    'congestion_index': round(index, 1),
                    'avg_wait_days': round(index / 20, 1)
                })
        
        df = pd.DataFrame(data)
        output_path = os.path.join(self.output_dir, "port_congestion_index.csv")
        df.to_csv(output_path, index=False)
        print(f"✓ 港口拥堵数据已保存: {output_path}")
        
        return df
    
    # ========== 综合数据获取 ==========
    
    def fetch_all_data(self):
        """
        获取所有可用的数据源
        """
        print("=" * 60)
        print("开始获取所有数据源...")
        print("=" * 60)
        
        results = {}
        
        # 1. 世界银行GDP数据
        print("\n[1/4] 世界银行数据")
        results['gdp'] = self.get_gdp_data()
        if not results['gdp'].empty:
            results['gdp'].to_csv(
                os.path.join(self.output_dir, "world_bank_gdp.csv"),
                index=False
            )
        
        # 2. 供应链枢纽天气数据
        print("\n[2/4] 天气数据")
        results['weather'] = self.get_weather_for_supply_chain_hubs(
            start_date='2024-01-01', 
            end_date='2024-06-30'  # 获取半年数据作为示例
        )
        
        # 3. 港口拥堵数据
        print("\n[3/4] 港口数据")
        results['port'] = self.get_port_congestion_index()
        
        # 4. 生成数据摘要
        print("\n[4/4] 生成数据摘要")
        summary = {
            'generated_at': datetime.now().isoformat(),
            'data_sources': {
                'gdp': len(results['gdp']) if not results['gdp'].empty else 0,
                'weather': len(results['weather']) if not results['weather'].empty else 0,
                'port': len(results['port']) if not results['port'].empty else 0
            }
        }
        
        with open(os.path.join(self.output_dir, "api_data_summary.json"), 'w') as f:
            json.dump(summary, f, indent=2)
        
        print("\n" + "=" * 60)
        print("数据获取完成!")
        print(f"数据保存目录: {os.path.abspath(self.output_dir)}")
        print("=" * 60)
        
        return results


# 需要numpy用于港口数据生成
import numpy as np


if __name__ == "__main__":
    client = DataAPIClient(output_dir="./data/api")
    client.fetch_all_data()
