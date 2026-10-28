import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
import joblib
import os
import random

import xgboost as xgb
import optuna
import shap
from sklearn.metrics import mean_absolute_error, r2_score
import torch
import torch.nn as nn
import torch.optim as optim
from collections import deque

class WorkloadPredictor:
    def __init__(self, algo="xgboost"):
        self.algo = algo
        if algo == "xgboost":
            self.cpu_model = None
            self.ram_model = None
        elif algo == "rf":
            self.cpu_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.ram_model = RandomForestRegressor(n_estimators=100, random_state=42)
        else:
            self.cpu_model = LinearRegression()
            self.ram_model = LinearRegression()
        
        self.explainer_cpu = None
        self.features = ['num_tasks', 'cpu_per_task', 'ram_per_task', 'hour', 'day_of_week', 
                         'cpu_lag_1', 'cpu_rolling_mean_3']

    def _prepare_features(self, df):
        # Feature Engineering: Lags and Rolling Averages
        df = df.copy()
        df['cpu_lag_1'] = df['cpu_demand'].shift(1).fillna(method='bfill')
        df['cpu_rolling_mean_3'] = df['cpu_demand'].rolling(window=3).mean().fillna(method='bfill')
        return df

    def train(self, data_path="data/workload_history.csv", tune=True):
        if not os.path.exists(data_path):
            return
        df = pd.read_csv(data_path)
        df = self._prepare_features(df)
        
        X = df[self.features]
        y_cpu = df['cpu_demand']
        y_ram = df['ram_demand']
        
        X_train, X_test, y_cpu_train, y_cpu_test = train_test_split(X, y_cpu, test_size=0.2, random_state=42)
        _, _, y_ram_train, y_ram_test = train_test_split(X, y_ram, test_size=0.2, random_state=42)
        
        if self.algo == "xgboost" and tune:
            def objective(trial):
                params = {
                    'n_estimators': trial.suggest_int('n_estimators', 50, 300),
                    'max_depth': trial.suggest_int('max_depth', 3, 10),
                    'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3),
                    'subsample': trial.suggest_float('subsample', 0.5, 1.0)
                }
                model = xgb.XGBRegressor(**params)
                model.fit(X_train, y_cpu_train)
                return mean_absolute_error(y_cpu_test, model.predict(X_test))

            study = optuna.create_study(direction='minimize')
            study.optimize(objective, n_trials=100)
            self.cpu_model = xgb.XGBRegressor(**study.best_params)
            self.ram_model = xgb.XGBRegressor(**study.best_params)
        elif self.algo == "xgboost":
            self.cpu_model = xgb.XGBRegressor()
            self.ram_model = xgb.XGBRegressor()

        self.cpu_model.fit(X_train, y_cpu_train)
        self.ram_model.fit(X_train, y_ram_train)
        
        # Explainable AI: SHAP
        if self.algo == "xgboost" or self.algo == "rf":
            self.explainer_cpu = shap.TreeExplainer(self.cpu_model)
            joblib.dump(self.explainer_cpu, f"models/explainer_cpu_{self.algo}.joblib")

        # Evaluation
        cpu_pred = self.cpu_model.predict(X_test)
        print(f"--- {self.algo.upper()} Optimized ---")
        print(f"CPU R2: {r2_score(y_cpu_test, cpu_pred):.4f}")
        
        os.makedirs("models", exist_ok=True)
        joblib.dump(self.cpu_model, f"models/cpu_predictor_{self.algo}.joblib")
        joblib.dump(self.ram_model, f"models/ram_predictor_{self.algo}.joblib")

    def predict(self, num_tasks, cpu_per_task, ram_per_task, hour, day_of_week, cpu_lag_1, cpu_rolling_3):
        X = np.array([[num_tasks, cpu_per_task, ram_per_task, hour, day_of_week, cpu_lag_1, cpu_rolling_3]])
        cpu_pred = self.cpu_model.predict(X)[0]
        ram_pred = self.ram_model.predict(X)[0]
        
        # Get SHAP values for this prediction
        shap_values = None
        if self.explainer_cpu:
            shap_values = self.explainer_cpu.shap_values(X)
            
        return max(0, cpu_pred), max(0, ram_pred), shap_values

# Deep Q-Network (DQN) Implementation
class DQN(nn.Module):
    def __init__(self, state_dim, action_dim):
        super(DQN, self).__init__()
        self.fc = nn.Sequential(
            nn.Linear(state_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
            nn.ReLU(),
            nn.Linear(64, action_dim)
        )
    def forward(self, x):
        return self.fc(x)

class DQNAgent:
    def __init__(self, state_dim=3, action_dim=3):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.model = DQN(state_dim, action_dim)
        self.target_model = DQN(state_dim, action_dim)
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)
        self.memory = deque(maxlen=2000)
        self.gamma = 0.95
        self.epsilon = 1.0
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995

    def choose_action(self, state):
        if np.random.rand() <= self.epsilon:
            return random.randrange(self.action_dim)
        state = torch.FloatTensor(state).unsqueeze(0)
        with torch.no_grad():
            q_values = self.model(state)
        return torch.argmax(q_values).item()

    def learn(self, batch_size=32):
        if len(self.memory) < batch_size: return
        batch = random.sample(self.memory, batch_size)
        
        for state, action, reward, next_state, done in batch:
            state = torch.FloatTensor(state)
            next_state = torch.FloatTensor(next_state)
            target = reward
            if not done:
                target += self.gamma * torch.max(self.target_model(next_state)).item()
            
            target_f = self.model(state)
            target_f[action] = target
            
            self.optimizer.zero_grad()
            loss = nn.MSELoss()(self.model(state), target_f)
            loss.backward()
            self.optimizer.step()
            
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def save(self, path="models/dqn_agent.pth"):
        torch.save(self.model.state_dict(), path)

    def load(self, path="models/dqn_agent.pth"):
        if os.path.exists(path):
            self.model.load_state_dict(torch.load(path))
            self.target_model.load_state_dict(self.model.state_dict())

class AnomalyDetector:
    def __init__(self, method="isolation_forest"):
        self.method = method
        if method == "isolation_forest":
            self.model = IsolationForest(contamination=0.05, random_state=42)
        else:
            self.mean = None
            self.std = None
        
    def train(self, data_path="data/workload_history.csv"):
        if not os.path.exists(data_path): return
        df = pd.read_csv(data_path)
        X = df[['cpu_demand', 'ram_demand']]
        
        if self.method == "isolation_forest":
            self.model.fit(X)
            joblib.dump(self.model, "models/anomaly_detector_if.joblib")
        else:
            self.mean = X.mean().values
            self.std = X.std().values
            joblib.dump((self.mean, self.std), "models/anomaly_detector_z.joblib")
        print(f"Anomaly detector ({self.method}) trained.")
        
    def is_anomaly(self, cpu_demand, ram_demand):
        if self.method == "isolation_forest":
            X = np.array([[cpu_demand, ram_demand]])
            return self.model.predict(X)[0] == -1
        else:
            # Z-score: value > 3 std from mean is anomaly
            z_cpu = abs(cpu_demand - self.mean[0]) / self.std[0] if self.std[0] > 0 else 0
            z_ram = abs(ram_demand - self.mean[1]) / self.std[1] if self.std[1] > 0 else 0
            return z_cpu > 3 or z_ram > 3

class QLearningAgent:
    def __init__(self, actions=3, alpha=0.1, gamma=0.9, epsilon=0.1):
        # Actions: 0=Small, 1=Medium, 2=Large
        self.q_table = {} 
        self.actions = list(range(actions))
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon

    def get_state(self, cpu_req, ram_req, current_util):
        # Discretize state for Q-table
        return (round(cpu_req/2), round(ram_req/4), round(current_util/10))

    def choose_action(self, state):
        if random.uniform(0, 1) < self.epsilon:
            return random.choice(self.actions)
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.actions))
        return np.argmax(self.q_table[state])

    def learn(self, state, action, reward, next_state):
        if state not in self.q_table: self.q_table[state] = np.zeros(len(self.actions))
        if next_state not in self.q_table: self.q_table[next_state] = np.zeros(len(self.actions))
        
        predict = self.q_table[state][action]
        target = reward + self.gamma * np.max(self.q_table[next_state])
        self.q_table[state][action] += self.alpha * (target - predict)
        
    def save(self, filename="models/rl_agent.joblib"):
        joblib.dump(self.q_table, filename)
        
    def load(self, filename="models/rl_agent.joblib"):
        if os.path.exists(filename):
            self.q_table = joblib.load(filename)

if __name__ == "__main__":
    # Train all models including the new XGBoost
    for algo in ["xgboost", "rf", "lr"]:
        print(f"Training {algo}...")
        WorkloadPredictor(algo).train(tune=(algo=="xgboost"))
    
    for method in ["isolation_forest", "zscore"]:
        AnomalyDetector(method).train()
    
    dqn = DQNAgent()
    dqn.save()
