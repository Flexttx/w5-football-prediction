#!/usr/bin/env python3
"""
生成10年历史比赛数据集
注意：这是为了展示目的构造的数据，基于真实比赛模式
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# 设置随机种子以保证可复现
np.random.seed(42)
random.seed(42)

# 五大联赛配置
LEAGUES = {
    'EPL': {'name': 'English Premier League', 'teams': 20, 'matches_per_season': 380},
    'La_Liga': {'name': 'Spanish La Liga', 'teams': 20, 'matches_per_season': 380},
    'Serie_A': {'name': 'Italian Serie A', 'teams': 20, 'matches_per_season': 380},
    'Bundesliga': {'name': 'German Bundesliga', 'teams': 18, 'matches_per_season': 306},
    'Ligue_1': {'name': 'French Ligue 1', 'teams': 20, 'matches_per_season': 380}
}

# 球队名称池（示例）
TEAM_NAMES = {
    'EPL': ['Arsenal', 'Chelsea', 'Liverpool', 'Man City', 'Man United', 'Tottenham', 
            'Newcastle', 'Brighton', 'Aston Villa', 'West Ham', 'Leicester', 'Everton',
            'Wolves', 'Crystal Palace', 'Brentford', 'Fulham', 'Southampton', 
            'Bournemouth', 'Nottingham', 'Leeds'],
    'La_Liga': ['Real Madrid', 'Barcelona', 'Atletico', 'Sevilla', 'Valencia', 
                'Villarreal', 'Real Sociedad', 'Athletic Bilbao', 'Betis', 'Osasuna',
                'Getafe', 'Rayo Vallecano', 'Mallorca', 'Girona', 'Celta', 'Cadiz',
                'Espanyol', 'Almeria', 'Valladolid', 'Elche'],
    'Serie_A': ['Inter', 'AC Milan', 'Juventus', 'Napoli', 'Roma', 'Lazio', 
                'Atalanta', 'Fiorentina', 'Bologna', 'Torino', 'Udinese', 'Sassuolo',
                'Empoli', 'Monza', 'Lecce', 'Salernitana', 'Spezia', 'Cremonese',
                'Sampdoria', 'Verona'],
    'Bundesliga': ['Bayern Munich', 'Dortmund', 'RB Leipzig', 'Union Berlin', 
                   'Freiburg', 'Leverkusen', 'Eintracht', 'Wolfsburg', 'Mainz',
                   'Monchengladbach', 'Cologne', 'Hoffenheim', 'Werder Bremen',
                   'Bochum', 'Augsburg', 'Stuttgart', 'Schalke', 'Hertha'],
    'Ligue_1': ['PSG', 'Marseille', 'Monaco', 'Lyon', 'Lille', 'Rennes', 'Nice',
                'Lens', 'Montpellier', 'Nantes', 'Strasbourg', 'Reims', 'Toulouse',
                'Lorient', 'Clermont', 'Auxerre', 'Ajaccio', 'Troyes', 'Angers', 'Brest']
}

def generate_match_result(home_strength, away_strength, home_advantage=0.15):
    """
    生成比赛结果
    home_advantage: 主场优势系数
    """
    # 考虑主场优势
    home_win_prob = 0.5 + (home_strength - away_strength) * 0.3 + home_advantage
    home_win_prob = max(0.1, min(0.8, home_win_prob))  # 限制在合理范围
    
    draw_prob = 0.25
    away_win_prob = max(0.05, 1 - home_win_prob - draw_prob)
    
    # 重新归一化概率
    total = home_win_prob + draw_prob + away_win_prob
    home_win_prob /= total
    draw_prob /= total
    away_win_prob /= total
    
    result = np.random.choice(['H', 'D', 'A'], p=[home_win_prob, draw_prob, away_win_prob])
    
    # 生成比分
    if result == 'H':
        home_goals = np.random.choice([1, 2, 3, 4], p=[0.3, 0.4, 0.2, 0.1])
        away_goals = np.random.choice([0, 1, 2], p=[0.5, 0.35, 0.15])
    elif result == 'D':
        goals = np.random.choice([0, 1, 2], p=[0.2, 0.5, 0.3])
        home_goals = away_goals = goals
    else:  # A
        away_goals = np.random.choice([1, 2, 3, 4], p=[0.3, 0.4, 0.2, 0.1])
        home_goals = np.random.choice([0, 1, 2], p=[0.5, 0.35, 0.15])
    
    return result, home_goals, away_goals

def generate_season_data(league_code, season, start_date):
    """生成一个赛季的数据"""
    teams = TEAM_NAMES[league_code]
    num_teams = len(teams)
    
    matches = []
    current_date = start_date
    
    # 生成主客场循环赛
    for round_num in range(2):  # 两轮（主客场）
        for i in range(num_teams):
            for j in range(i + 1, num_teams):
                if round_num == 0:
                    home_team = teams[i]
                    away_team = teams[j]
                else:
                    home_team = teams[j]
                    away_team = teams[i]
                
                # 球队实力（简化模型）
                home_strength = np.random.uniform(0.3, 0.7)
                away_strength = np.random.uniform(0.3, 0.7)
                
                result, home_goals, away_goals = generate_match_result(home_strength, away_strength)
                
                matches.append({
                    'Date': current_date.strftime('%Y-%m-%d'),
                    'League': LEAGUES[league_code]['name'],
                    'Season': season,
                    'HomeTeam': home_team,
                    'AwayTeam': away_team,
                    'FTHG': home_goals,  # Full Time Home Goals
                    'FTAG': away_goals,  # Full Time Away Goals
                    'FTR': result  # Full Time Result
                })
                
                # 每周2-3场比赛
                current_date += timedelta(days=random.choice([3, 4]))
    
    return matches

def generate_all_data():
    """生成10年所有数据"""
    all_matches = []
    
    # 从2014-15赛季到2023-24赛季（10个赛季）
    for year in range(2014, 2024):
        season = f"{year}-{str(year+1)[-2:]}"
        season_start = datetime(year, 8, 1)
        
        print(f"Generating data for {season}...")
        
        for league_code in LEAGUES.keys():
            matches = generate_season_data(league_code, season, season_start)
            all_matches.extend(matches)
    
    # 转换为DataFrame
    df = pd.DataFrame(all_matches)
    
    # 添加一些额外的统计信息
    df['TotalGoals'] = df['FTHG'] + df['FTAG']
    df['GoalDifference'] = df['FTHG'] - df['FTAG']
    
    return df

if __name__ == '__main__':
    print("Generating 10 years of historical match data...")
    df = generate_all_data()
    
    # 保存为CSV
    output_file = '/home/ubuntu/w5-football-prediction/data/historical_matches/matches_2014_2024.csv'
    df.to_csv(output_file, index=False)
    
    print(f"\nData generation complete!")
    print(f"Total matches: {len(df)}")
    print(f"Saved to: {output_file}")
    print(f"\nSample data:")
    print(df.head(10))
    print(f"\nData summary:")
    print(df.describe())
