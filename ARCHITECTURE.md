# 🏛 Project Architecture: CloudOptima

This document outlines the high-level architecture and data flow of the **CloudOptima** AI-Powered Resource Orchestrator.

## 🗺 System Overview

```mermaid
graph TD
    subgraph UI_Layer [User Interface Layer]
        A[Streamlit Dashboard] --> B[Real-time Monitoring]
        A --> C[Simulation Controls]
    end

    subgraph Orchestration_Layer [Orchestration & Simulation Engine]
        D[SmartAllocator] <--> E[AutoScaler]
        D --> F[VM Instance Management]
        E --> G[Resource Provisioning]
    end

    subgraph AI_Intelligence [AI/ML Intelligence Layer]
        H[XGBoost Predictor] -- Demand Forecast --> E
        I[DQN Scheduler] -- Task Placement --> D
        J[Isolation Forest] -- Anomaly Alerts --> A
        K[SHAP/LIME] -- Explainability --> A
    end

    subgraph Data_Layer [Data & Storage Layer]
        L[(Workload History CSV)] --> H
        M[(Trained Models .joblib/.pth)] <--> AI_Intelligence
        N[In-memory State] <--> Orchestration_Layer
    end

    subgraph Cloud_Infrastructure [Multi-Cloud Simulation]
        O[AWS Profile]
        P[Azure Profile]
        Q[GCP Profile]
    end

    Orchestration_Layer <--> Cloud_Infrastructure
```

---

## 🏗 Pipeline Architecture (Sequential Flow)

The system follows a modular pipeline architecture, moving from raw data ingestion to intelligent resource provisioning:

![Pipeline Architecture](./project_figures/fig_2_1_architecture_pipeline.png)

### 1. Data Ingestion & Engineering
- **Workload History**: Ingests high-fidelity CSV traces and historical cloud usage.
- **Feature Pipeline**: Automatically generates time-series features (Lags, Rolling Averages, Temporal Lags).

### 2. Optimization & Training
- **Optuna Tuning**: Automated Bayesian search for optimal XGBoost and DQN hyperparameters.
- **Hybrid Model**: Combines supervised learning (XGBoost) for demand forecasting with Reinforcement Learning (DQN) for task placement.

### 3. Intelligence & Explainability
- **Anomaly Detection**: Real-time screening via Isolation Forest to identify outliers and potential leaks.
- **Explainable AI (XAI)**: SHAP-driven transparency to ensure every allocation decision is interpretable.

### 4. Provisioning & Evaluation
- **Smart Allocator**: Final placement engine that manages the multi-cloud VM fleet.
- **Performance Feed**: Real-time evaluation of R² scores and cost-savings percentages.
