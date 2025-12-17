#!/usr/bin/env python3
"""
下载真实的10年历史比赛数据
数据源：football-data.co.uk
"""

import pandas as pd
import requests
import time
import os

# 五大联赛配置
LEAGUES = {
    'E0': 'English Premier League',
    'SP1': 'Spanish La Liga',
    'I1': 'Italian Serie A',
    'D1': 'German Bundesliga',
    'F1': 'French Ligue 1'
}

# 赛季列表（2014-15 到 2023-24）
SEASONS = [
    '1415', '1516', '1617', '1718', '1819',
    '1920', '2021', '2122', '2223', '2324'
]

def download_season_data(league_code, season):
    """下载单个赛季的数据"""
    url = f"https://www.football-data.co.uk/mmz4281/{season}/{league_code}.csv"
    
    try:
        print(f"Downloading {LEAGUES[league_code]} {season}...")
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            # 保存原始CSV
            temp_file = f"/tmp/{league_code}_{season}.csv"
            with open(temp_file, 'wb') as f:
                f.write(response.content)
            
            # 读取并标准化
            df = pd.read_csv(temp_file, encoding='latin1')
            
            # 添加联赛和赛季信息
            df['League'] = LEAGUES[league_code]
            df['Season'] = f"20{season[:2]}-{season[2:]}"
            
            # 只保留核心列
            core_columns = ['Date', 'League', 'Season', 'HomeTeam', 'AwayTeam', 
                          'FTHG', 'FTAG', 'FTR']
            
            # 检查哪些列存在
            available_columns = [col for col in core_columns if col in df.columns]
            df_clean = df[available_columns].copy()
            
            # 删除临时文件
            os.remove(temp_file)
            
            print(f"  ✓ Downloaded {len(df_clean)} matches")
            return df_clean
        else:
            print(f"  ✗ Failed (HTTP {response.status_code})")
            return None
            
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
        return None

def download_all_data():
    """下载所有数据"""
    all_data = []
    
    for season in SEASONS:
        for league_code in LEAGUES.keys():
            df = download_season_data(league_code, season)
            if df is not None:
                all_data.append(df)
            time.sleep(1)  # 避免请求过快
    
    if not all_data:
        print("No data downloaded!")
        return None
    
    # 合并所有数据
    combined_df = pd.concat(all_data, ignore_index=True)
    
    # 数据清洗
    combined_df = combined_df.dropna(subset=['FTHG', 'FTAG', 'FTR'])
    
    # 确保数据类型正确
    combined_df['FTHG'] = combined_df['FTHG'].astype(int)
    combined_df['FTAG'] = combined_df['FTAG'].astype(int)
    
    # 添加额外统计
    combined_df['TotalGoals'] = combined_df['FTHG'] + combined_df['FTAG']
    combined_df['GoalDifference'] = combined_df['FTHG'] - combined_df['FTAG']
    
    return combined_df

if __name__ == '__main__':
    print("=" * 70)
    print("Downloading REAL historical match data from football-data.co.uk")
    print("=" * 70)
    print()
    
    df = download_all_data()
    
    if df is not None:
        # 保存数据
        output_file = '/home/ubuntu/w5-football-prediction/data/historical_matches/matches_2014_2024.csv'
        df.to_csv(output_file, index=False)
        
        print()
        print("=" * 70)
        print("Download Complete!")
        print("=" * 70)
        print(f"Total matches: {len(df)}")
        print(f"Saved to: {output_file}")
        print()
        print("Data summary by league:")
        print(df.groupby('League').size().to_string())
        print()
        print("Data summary by season:")
        print(df.groupby('Season').size().to_string())
        print()
        print("Sample data:")
        print(df.head(10))
    else:
        print("Failed to download data!")
