from flask import Flask, render_template, request, jsonify, session
from data_updater import update_all, update_standings, update_matches, update_scorers
from scheduler import scheduler
from model import EPLPredictor
import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or 'dev-secret-key-2026'

DB_PATH = 'data/epl.db'
predictor = EPLPredictor()

# ---------- Database Helper ----------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_team_strength(team_name):
    """Get team strength from stored standings."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT points FROM standings WHERE team_name = ?", (team_name,))
    row = cursor.fetchone()
    conn.close()
    return row['points'] if row else 50

def get_team_form(team_name):
    """Get recent form from stored matches."""
    conn = get_db()
    cursor = conn.cursor()
    # Get last 5 matches where this team played
    cursor.execute('''
        SELECT home_team, away_team, home_goals, away_goals 
        FROM matches 
        WHERE (home_team = ? OR away_team = ?) AND status = 'finished'
        ORDER BY match_date DESC
        LIMIT 5
    ''', (team_name, team_name))
    matches = cursor.fetchall()
    conn.close()
    
    form_points = 0
    for match in matches:
        if match['home_team'] == team_name:
            if match['home_goals'] > match['away_goals']:
                form_points += 3
            elif match['home_goals'] == match['away_goals']:
                form_points += 1
        else:
            if match['away_goals'] > match['home_goals']:
                form_points += 3
            elif match['away_goals'] == match['home_goals']:
                form_points += 1
    
    return form_points / max(len(matches), 1)

# ---------- Routes ----------

@app.route('/')
def index():
    """Homepage."""
    return render_template('index.html')

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    """Match prediction page with team selection and result."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Get teams from database
    cursor.execute("SELECT name FROM teams ORDER BY name")
    teams = [row['name'] for row in cursor.fetchall()]
    
    # If no teams in DB, fetch from API and insert
    if not teams:
        from data_fetcher import fetch_teams
        teams_response = fetch_teams('PL')
        if teams_response and 'teams' in teams_response:
            teams = [t['name'] for t in teams_response['teams']]
            for team in teams:
                cursor.execute("INSERT OR IGNORE INTO teams (name) VALUES (?)", (team,))
            conn.commit()
    
    conn.close()
    
    prediction_result = None
    if request.method == 'POST':
        home_team = request.form.get('home_team')
        away_team = request.form.get('away_team')
        
        if home_team and away_team:
            home_strength = get_team_strength(home_team)
            away_strength = get_team_strength(away_team)
            home_form = get_team_form(home_team)
            away_form = get_team_form(away_team)
            
            prediction_result = predictor.predict_match(
                home_team, away_team,
                home_strength, away_strength,
                home_form, away_form
            )
            if prediction_result:
                prediction_result['home_team'] = home_team
                prediction_result['away_team'] = away_team
            else:
                prediction_result = {
                    'result': 'Unable to predict',
                    'confidence': '0%',
                    'home_team': home_team,
                    'away_team': away_team
                }
    
    return render_template('predict.html', 
                         teams=teams, 
                         prediction=prediction_result)

@app.route('/standings')
def standings():
    """Display current standings from database."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM standings ORDER BY position")
    standings_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return render_template('standings.html', standings=standings_data)

@app.route('/matches')
def matches():
    """Display recent matches."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM matches ORDER BY match_date DESC LIMIT 30")
    matches_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return render_template('matches.html', matches=matches_data)

@app.route('/top-scorer')
def top_scorer():
    """Display top scorers and predictions."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scorers ORDER BY goals DESC")
    scorers_data = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    # Predict top scorers (using stored standings for team strength)
    predicted = predictor.predict_top_scorer(scorers_data, [])
    return render_template('top_scorer.html', 
                         scorers=predicted, 
                         current_scorers=scorers_data)

@app.route('/admin/refresh')
def admin_refresh():
    """Manually trigger data refresh."""
    success = update_all()
    if success:
        return "✅ Data refreshed successfully!"
    return "⚠️ Data refresh completed with errors."

@app.route('/admin/status')
def admin_status():
    """Return status of stored data."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM standings")
    standings_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM matches")
    matches_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scorers")
    scorers_count = cursor.fetchone()[0]
    
    # Get last update times
    cursor.execute("SELECT last_updated FROM standings ORDER BY last_updated DESC LIMIT 1")
    last_standings = cursor.fetchone()
    cursor.execute("SELECT last_updated FROM matches ORDER BY last_updated DESC LIMIT 1")
    last_matches = cursor.fetchone()
    cursor.execute("SELECT last_updated FROM scorers ORDER BY last_updated DESC LIMIT 1")
    last_scorers = cursor.fetchone()
    
    conn.close()
    
    return jsonify({
        'standings_count': standings_count,
        'matches_count': matches_count,
        'scorers_count': scorers_count,
        'last_standings_update': last_standings[0] if last_standings else None,
        'last_matches_update': last_matches[0] if last_matches else None,
        'last_scorers_update': last_scorers[0] if last_scorers else None
    })

@app.route('/api/predict', methods=['POST'])
def api_predict():
    """API endpoint for predictions."""
    data = request.json
    home_team = data.get('home_team')
    away_team = data.get('away_team')
    
    if not home_team or not away_team:
        return jsonify({'error': 'Missing team names'}), 400
    
    home_strength = get_team_strength(home_team)
    away_strength = get_team_strength(away_team)
    home_form = get_team_form(home_team)
    away_form = get_team_form(away_team)
    
    result = predictor.predict_match(
        home_team, away_team,
        home_strength, away_strength,
        home_form, away_form
    )
    if result:
        result['home_team'] = home_team
        result['away_team'] = away_team
    else:
        result = {'error': 'Prediction failed'}
    
    return jsonify(result)

if __name__ == '__main__':
    # Run initial data load (use 2026 season)
    print("📊 Loading initial data for 2026/2027 season...")
    update_all(season='2026')
    
    # Start background scheduler (runs daily)
    print("⏰ Starting background scheduler...")
    scheduler.start()
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
    