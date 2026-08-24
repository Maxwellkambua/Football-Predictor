import sqlite3
from data_fetcher import fetch_standings, fetch_matches, fetch_scorers, fetch_teams
from datetime import datetime
import os

DB_PATH = 'data/epl.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def update_standings(season='2026'):
    print("📊 Updating standings...")
    standings_data = fetch_standings('PL', season)
    
    if not standings_data:
        print("⚠️ No standings data received.")
        return False
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM standings WHERE season = ?", (season,))
    
    for item in standings_data:
        team = item.get('team', {})
        team_name = team.get('name', '') if isinstance(team, dict) else str(team)
        
        cursor.execute('''
            INSERT INTO standings (
                team_name, position, played_games, won, draw, lost,
                goal_difference, points, form, season, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            team_name,
            item.get('position', 0),
            item.get('playedGames', 0),
            item.get('won', 0),
            item.get('draw', 0),
            item.get('lost', 0),
            item.get('goalDifference', 0),
            item.get('points', 0),
            item.get('form', ''),
            season,
            datetime.now().isoformat()
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Updated standings: {len(standings_data)} teams")
    return True

def update_matches(season='2026'):
    print("📊 Updating matches...")
    matches_data = fetch_matches('PL', season)
    
    if not matches_data or 'matches' not in matches_data:
        print("⚠️ No matches data received.")
        return False
    
    conn = get_db()
    cursor = conn.cursor()
    
    matches = matches_data.get('matches', [])
    for match in matches:
        match_id = str(match.get('id', ''))
        home = match.get('homeTeam', {}).get('name', '')
        away = match.get('awayTeam', {}).get('name', '')
        score = match.get('score', {}).get('fullTime', {})
        home_goals = score.get('home')
        away_goals = score.get('away')
        status = match.get('status', 'scheduled')
        match_date = match.get('utcDate', '').split('T')[0] if match.get('utcDate') else None
        
        cursor.execute('''
            INSERT OR REPLACE INTO matches (
                match_id, home_team, away_team, home_goals, away_goals,
                status, match_date, season, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            match_id, home, away, home_goals, away_goals,
            status, match_date, season, datetime.now().isoformat()
        ))
    
    conn.commit()
    conn.close()
    print(f"✅ Updated matches: {len(matches)} matches")
    return True

def update_scorers(season='2026'):
    print("📊 Updating scorers...")
    scorers_data = fetch_scorers('PL', season)
    
    # scorers_data should now always be a list (even if empty or fallback)
    if not scorers_data:
        print("⚠️ No scorers data received.")
        return False
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM scorers WHERE season = ?", (season,))
    
    inserted = 0
    for scorer in scorers_data:
        # Each scorer should be a dict with 'player', 'team', 'goals'
        if not isinstance(scorer, dict):
            print(f"⚠️ Skipping non-dict scorer: {scorer}")
            continue
        
        player = scorer.get('player', {})
        team = scorer.get('team', {})
        
        # Handle both dict and string fallbacks
        if isinstance(player, dict):
            player_name = player.get('name', 'Unknown')
        else:
            player_name = str(player)
        
        if isinstance(team, dict):
            team_name = team.get('name', '')
        else:
            team_name = str(team)
        
        goals = scorer.get('goals', 0)
        assists = scorer.get('assists', 0)
        
        cursor.execute('''
            INSERT INTO scorers (
                player_name, team_name, goals, assists, season, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            player_name, team_name, goals, assists,
            season, datetime.now().isoformat()
        ))
        inserted += 1
    
    conn.commit()
    conn.close()
    print(f"✅ Updated scorers: {inserted} players")
    return True

def update_all(season='2026'):
    print(f"🔄 Starting full data update for season {season}...")
    success = True
    success &= update_standings(season)
    success &= update_matches(season)
    success &= update_scorers(season)
    
    if success:
        print("✅ All data updated successfully!")
    else:
        print("⚠️ Some updates may have failed.")
    return success

if __name__ == '__main__':
    update_all()
    