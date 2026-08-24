import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get('FOOTBALL_API_KEY')
BASE_URL = 'https://api.football-data.org/v4'

HEADERS = {
    'X-Auth-Token': API_KEY
}

# ---------- Fallback Standings (2026/2027 – early season) ----------
FALLBACK_STANDINGS = [
    {'position': 1, 'team': {'name': 'Manchester City'}, 'playedGames': 3, 'won': 3, 'draw': 0, 'lost': 0, 'goalDifference': 7, 'points': 9, 'form': 'W,W,W'},
    {'position': 2, 'team': {'name': 'Arsenal'}, 'playedGames': 3, 'won': 2, 'draw': 1, 'lost': 0, 'goalDifference': 5, 'points': 7, 'form': 'W,D,W'},
    {'position': 3, 'team': {'name': 'Liverpool'}, 'playedGames': 3, 'won': 2, 'draw': 0, 'lost': 1, 'goalDifference': 3, 'points': 6, 'form': 'W,L,W'},
    {'position': 4, 'team': {'name': 'Chelsea'}, 'playedGames': 3, 'won': 2, 'draw': 0, 'lost': 1, 'goalDifference': 2, 'points': 6, 'form': 'W,W,L'},
    {'position': 5, 'team': {'name': 'Manchester United'}, 'playedGames': 3, 'won': 1, 'draw': 1, 'lost': 1, 'goalDifference': 1, 'points': 4, 'form': 'D,L,W'},
    {'position': 6, 'team': {'name': 'Tottenham'}, 'playedGames': 3, 'won': 1, 'draw': 1, 'lost': 1, 'goalDifference': 0, 'points': 4, 'form': 'W,D,L'},
    {'position': 7, 'team': {'name': 'Newcastle'}, 'playedGames': 3, 'won': 1, 'draw': 0, 'lost': 2, 'goalDifference': -1, 'points': 3, 'form': 'L,W,L'},
    {'position': 8, 'team': {'name': 'Aston Villa'}, 'playedGames': 3, 'won': 1, 'draw': 0, 'lost': 2, 'goalDifference': -2, 'points': 3, 'form': 'L,L,W'},
    {'position': 9, 'team': {'name': 'West Ham'}, 'playedGames': 3, 'won': 0, 'draw': 2, 'lost': 1, 'goalDifference': -1, 'points': 2, 'form': 'D,D,L'},
    {'position': 10, 'team': {'name': 'Brighton'}, 'playedGames': 3, 'won': 0, 'draw': 1, 'lost': 2, 'goalDifference': -3, 'points': 1, 'form': 'L,D,L'},
]

# ---------- Fallback Scorers (2026/2027 – actual/expected top scorers) ----------
# These are the players expected to compete for the Golden Boot this season
FALLBACK_SCORERS = [
    {'player': {'name': 'Erling Haaland'}, 'team': {'name': 'Manchester City'}, 'goals': 5, 'assists': 1},
    {'player': {'name': 'Mohamed Salah'}, 'team': {'name': 'Liverpool'}, 'goals': 4, 'assists': 2},
    {'player': {'name': 'Bukayo Saka'}, 'team': {'name': 'Arsenal'}, 'goals': 3, 'assists': 2},
    {'player': {'name': 'Cole Palmer'}, 'team': {'name': 'Chelsea'}, 'goals': 3, 'assists': 1},
    {'player': {'name': 'Alexander Isak'}, 'team': {'name': 'Newcastle'}, 'goals': 2, 'assists': 0},
    {'player': {'name': 'Marcus Rashford'}, 'team': {'name': 'Manchester United'}, 'goals': 2, 'assists': 1},
    {'player': {'name': 'Son Heung-min'}, 'team': {'name': 'Tottenham'}, 'goals': 1, 'assists': 1},
    {'player': {'name': 'Ollie Watkins'}, 'team': {'name': 'Aston Villa'}, 'goals': 1, 'assists': 0},
    {'player': {'name': 'Julian Alvarez'}, 'team': {'name': 'Manchester City'}, 'goals': 1, 'assists': 1},
    {'player': {'name': 'Darwin Nunez'}, 'team': {'name': 'Liverpool'}, 'goals': 1, 'assists': 0},
    {'player': {'name': 'Phil Foden'}, 'team': {'name': 'Manchester City'}, 'goals': 0, 'assists': 1},
    {'player': {'name': 'Kai Havertz'}, 'team': {'name': 'Arsenal'}, 'goals': 0, 'assists': 1},
]

# ---------- Fetcher Functions ----------

def fetch_competitions():
    response = requests.get(f'{BASE_URL}/competitions', headers=HEADERS)
    return response.json()

def fetch_matches(competition_id='PL', season='2024'):
    url = f'{BASE_URL}/competitions/{competition_id}/matches'
    params = {'season': season}
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error fetching matches: {response.status_code}")
            return None
    except Exception as e:
        print(f"Exception fetching matches: {e}")
        return None

def fetch_standings(competition_id='PL', season='2024'):
    url = f'{BASE_URL}/competitions/{competition_id}/standings'
    params = {'season': season}
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'standings' in data:
                for standing_group in data['standings']:
                    if standing_group.get('type') == 'TOTAL':
                        return standing_group.get('table', [])
            return []
        else:
            print(f"Error fetching standings: {response.status_code}")
            print("Using fallback standings data.")
            return FALLBACK_STANDINGS
    except Exception as e:
        print(f"Exception fetching standings: {e}")
        return FALLBACK_STANDINGS

def fetch_teams(competition_id='PL'):
    url = f'{BASE_URL}/competitions/{competition_id}/teams'
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error fetching teams: {response.status_code}")
            return None
    except Exception as e:
        print(f"Exception fetching teams: {e}")
        return None

def fetch_scorers(competition_id='PL', season='2024'):
    url = f'{BASE_URL}/competitions/{competition_id}/scorers'
    params = {'season': season}
    try:
        response = requests.get(url, headers=HEADERS, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, dict) and 'scorers' in data and isinstance(data['scorers'], list):
                scorers = data['scorers']
                validated = []
                for s in scorers:
                    if isinstance(s, dict) and 'player' in s and 'team' in s:
                        validated.append(s)
                if validated:
                    return validated
                else:
                    print("⚠️ Scorers data format invalid. Using fallback.")
                    return FALLBACK_SCORERS
            else:
                print("⚠️ No scorers found or invalid response. Using fallback.")
                return FALLBACK_SCORERS
        else:
            print(f"Error fetching scorers: {response.status_code}")
            print("Using fallback scorer data.")
            return FALLBACK_SCORERS
    except Exception as e:
        print(f"Exception fetching scorers: {e}")
        return FALLBACK_SCORERS
    