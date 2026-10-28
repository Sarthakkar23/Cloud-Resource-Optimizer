# Repository Guidelines

## Project Overview
The **Cloud Computing Resource Optimiser** is an AI-powered simulation tool designed to optimize cloud resource allocation using machine learning. It features workload prediction, auto-scaling, anomaly detection, and a real-time dashboard.

## Project Structure & Module Organization
- `app.py`: Main entry point for the Streamlit dashboard and UI.
- `engine.py`: Core simulation logic, including resource allocation, auto-scaling, and fault simulation.
- `models.py`: Data models for VM instances and tasks.
- `ml_models.py`: Machine learning logic for demand prediction and anomaly detection.
- `data_generator.py`: Utility to generate synthetic historical workload data.
- `advanced_train.py`: Script to train models using real-world PlanetLab datasets.
- `data/`: Stores generated CSV datasets.
- `models/`: Stores trained ML models (`.joblib` files).

## Build, Test, and Development Commands
- **Install Dependencies**: `pip install -r requirements.txt`
- **Generate Data**: `python3 data_generator.py`
- **Train Models (Standard)**: `python3 ml_models.py`
- **Train Models (Advanced)**: `python3 advanced_train.py` (Real-world PlanetLab traces)
- **Run Application**: `streamlit run app.py`

## Coding Style & Naming Conventions
- Follow PEP 8 guidelines for Python code.
- Use descriptive variable names and type hinting where possible.

## AI/ML Features
- **Workload Prediction**: High-performance models (`XGBoost`, `RandomForest`) with **Optuna hyperparameter tuning**.
- **Feature Engineering**: Incorporates historical lags and rolling averages for time-series forecasting.
- **Explainable AI (XAI)**: Integrated **SHAP** values to provide transparency on AI resource predictions.
- **Deep Reinforcement Learning**: Upgraded from Q-Learning to **Deep Q-Network (DQN)** using PyTorch for complex resource scheduling.
- **Anomaly Detection**: Advanced detection using `IsolationForest` or `Z-score`.
- **Auto-scaling**: Proactive scaling based on high-accuracy XGBoost predictions.
