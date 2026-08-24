import numpy as np
import random
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle
import os

class EPLPredictor:
    def __init__(self):
        self.match_model = None
        
    def _get_team_strength(self, team_name, standings_data):
        """Get team strength from standings."""
        if not standings_data:
            return 50
        for team in standings_data:
            # Handle both dict and object formats
            if isinstance(team, dict):
                team_obj = team.get('team', {})
                if isinstance(team_obj, dict):
                    if team_obj.get('name') == team_name:
                        return team.get('points', 50)
                elif isinstance(team_obj, str):
                    if team_obj == team_name:
                        return team.get('points', 50)
                else:
                    # fallback: direct comparison
                    if team.get('team_name') == team_name or team.get('name') == team_name:
                        return team.get('points', 50)
            else:
                # not a dict, skip
                continue
        return 50

    def predict_match(self, home_team, away_team, home_strength, away_strength, home_form, away_form):
        """
        Predict match outcome using a smart rule-based system.
        Returns a dict with 'result' and 'confidence'.
        """
        # Use ML if trained
        if self.match_model is not None:
            try:
                features = np.array([[home_strength, away_strength, home_form, away_form, 1.0]])
                prediction = self.match_model.predict(features)[0]
                probabilities = self.match_model.predict_proba(features)[0]
                confidence = max(probabilities) * 100
                if prediction == 1:
                    result = "Home Win"
                elif prediction == 0:
                    result = "Draw"
                else:
                    result = "Away Win"
                return {'result': result, 'confidence': f"{confidence:.1f}%"}
            except Exception as e:
                print(f"ML error: {e}")
        
        # Fallback: smart rule-based prediction
        return self._smart_rule_based(home_team, away_team, home_strength, away_strength, home_form, away_form)
    
    def _smart_rule_based(self, home_team, away_team, home_strength, away_strength, home_form, away_form):
        """Smarter prediction using points difference and form."""
        # Points difference (higher = home team stronger)
        diff = home_strength - away_strength
        
        # Form adjustment (home/away form advantage)
        form_adj = (home_form - away_form) * 2
        
        # Home advantage (about 15% of points difference)
        home_adv = 3
        
        # Random factor for variability (simulates unpredictable football)
        rand_factor = random.uniform(-3, 3)
        
        # Combined score
        score = diff + form_adj + home_adv + rand_factor
        
        # Determine outcome based on score
        if score > 4:
            result = "Home Win"
            confidence = min(55 + (score * 3), 85)
        elif score < -4:
            result = "Away Win"
            confidence = min(55 + (abs(score) * 3), 85)
        else:
            # Close match
            rand = random.random()
            if rand > 0.6:
                result = "Home Win"
                confidence = 40 + random.random() * 20
            elif rand > 0.3:
                result = "Draw"
                confidence = 35 + random.random() * 20
            else:
                result = "Away Win"
                confidence = 40 + random.random() * 20
        
        return {
            'result': result,
            'confidence': f"{min(confidence, 95):.1f}%"
        }
    
    def predict_top_scorer(self, scorers_data, standings_data):
        """Predict top scorer based on current goals and team strength."""
        if not scorers_data:
            return [{'player': 'No data yet', 'team': 'N/A', 'current_goals': 0, 'predicted_goals': 0}]
        
        predictions = []
        for scorer in scorers_data:
            # Handle both API and fallback formats
            if isinstance(scorer, dict):
                player = scorer.get('player', {})
                team = scorer.get('team', {})
                goals = scorer.get('goals', 0)
            else:
                # If it's a simple list of names, skip
                continue
            
            if isinstance(player, dict):
                player_name = player.get('name', 'Unknown')
            else:
                player_name = str(player)
            
            if isinstance(team, dict):
                team_name = team.get('name', '')
            else:
                team_name = str(team)
            
            # Get team strength
            strength = self._get_team_strength(team_name, standings_data)
            
            # Project goals based on team strength and current goals
            if strength > 60:
                multiplier = 1.3 + random.uniform(0, 0.2)
            elif strength > 40:
                multiplier = 1.1 + random.uniform(0, 0.2)
            else:
                multiplier = 0.9 + random.uniform(0, 0.2)
            
            predicted = round(goals * multiplier + random.uniform(0, 2))
            
            predictions.append({
                'player': player_name,
                'team': team_name,
                'current_goals': goals,
                'predicted_goals': predicted
            })
        
        predictions.sort(key=lambda x: x['predicted_goals'], reverse=True)
        return predictions
    
    def train_with_historical_data(self, matches, standings):
        """Train the ML model with historical match data (optional)."""
        features = []
        labels = []
        for match in matches:
            home = match.get('homeTeam', {}).get('name', '')
            away = match.get('awayTeam', {}).get('name', '')
            home_goals = match.get('score', {}).get('fullTime', {}).get('home', 0)
            away_goals = match.get('score', {}).get('fullTime', {}).get('away', 0)
            
            home_str = self._get_team_strength(home, standings)
            away_str = self._get_team_strength(away, standings)
            
            features.append([home_str, away_str, home_goals, away_goals])
            
            if home_goals > away_goals:
                labels.append(1)
            elif home_goals == away_goals:
                labels.append(0)
            else:
                labels.append(-1)
        
        if len(features) < 10:
            return False
        
        X = np.array(features)
        y = np.array(labels)
        
        self.match_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.match_model.fit(X, y)
        return True
    
    def save_model(self, path='models/match_model.pkl'):
        os.makedirs('models', exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self.match_model, f)
        return True
    
    def load_model(self, path='models/match_model.pkl'):
        if os.path.exists(path):
            with open(path, 'rb') as f:
                self.match_model = pickle.load(f)
            return True
        return False
    