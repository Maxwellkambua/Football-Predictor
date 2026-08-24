import sqlite3
import os

DB_PATH = 'data/epl.db'

def init_db():
    """Initialize the database with all required tables."""
    os.makedirs('data', exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Drop existing tables (for clean start)
    cursor.executescript('''
        DROP TABLE IF EXISTS standings;
        DROP TABLE IF EXISTS matches;
        DROP TABLE IF EXISTS scorers;
        DROP TABLE IF EXISTS teams;
    ''')
    
    # Teams table
    cursor.execute('''
        CREATE TABLE teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            crest_url TEXT,
            last_updated DATE DEFAULT CURRENT_DATE
        )
    ''')
    
    # Standings table
    cursor.execute('''
        CREATE TABLE standings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL,
            position INTEGER,
            played_games INTEGER DEFAULT 0,
            won INTEGER DEFAULT 0,
            draw INTEGER DEFAULT 0,
            lost INTEGER DEFAULT 0,
            goal_difference INTEGER DEFAULT 0,
            points INTEGER DEFAULT 0,
            form TEXT,
            season TEXT,
            last_updated DATE DEFAULT CURRENT_DATE,
            FOREIGN KEY (team_name) REFERENCES teams(name)
        )
    ''')
    
    # Matches table
    cursor.execute('''
        CREATE TABLE matches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            match_id TEXT UNIQUE,
            home_team TEXT NOT NULL,
            away_team TEXT NOT NULL,
            home_goals INTEGER,
            away_goals INTEGER,
            status TEXT DEFAULT 'scheduled',
            match_date DATE,
            season TEXT,
            last_updated DATE DEFAULT CURRENT_DATE,
            FOREIGN KEY (home_team) REFERENCES teams(name),
            FOREIGN KEY (away_team) REFERENCES teams(name)
        )
    ''')
    
    # Scorers table
    cursor.execute('''
        CREATE TABLE scorers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            player_name TEXT NOT NULL,
            team_name TEXT NOT NULL,
            goals INTEGER DEFAULT 0,
            assists INTEGER DEFAULT 0,
            season TEXT,
            last_updated DATE DEFAULT CURRENT_DATE,
            FOREIGN KEY (team_name) REFERENCES teams(name)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")

if __name__ == '__main__':
    init_db()
    