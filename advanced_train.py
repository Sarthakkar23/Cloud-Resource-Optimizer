import pandas as pd
import numpy as np
import requests
import joblib
import os
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from ml_models import WorkloadPredictor, AnomalyDetector

def download_planetlab_data():
    base_url = "https://raw.githubusercontent.com/cloudsimplus/planetlab-workload-traces/master/20110303/"
    # Expanded list of traces for a "Heavy" dataset
    trace_files = [
        "75-130-96-12_static_oxfr_ma_charter_com_root",
        "ait05_us_es_root",
        "jupiter_cs_brown_edu_root",
        "146-179_surfsnel_dsl_internl_net_root",
        "chronos_disy_inf_uni-konstanz_de_root",
        "cs-planetlab4_cs_surrey_sfu_ca_root",
        "csplanetlab2_kaist_ac_kr_root",
        "ds-pl1_technion_ac_il_root",
        "dschinni_planetlab_extranet_uni-passau_de_root",
        "earth_cs_brown_edu_root",
        "fobos_cecalc_ula_ve_root",
        "gschembra4_diit_unict_it_root",
        "host3-plb_loria_fr_root",
        "host4-plb_loria_fr_root",
        "kc-sce-plab2_umkc_edu_root",
        "node1_planetlab_albany_edu_root",
        "onelab2_iet_unipi_it_root",
        "planetlab-1_sjtu_edu_cn_root",
        "planetlab1_cs_uoregon_edu_root",
        "planetlab1_doit_wisc_edu_root"
    ]
    
    all_data = []
    for i, file in enumerate(trace_files):
        url = base_url + file
        print(f"Downloading trace {i+1}/{len(trace_files)}: {file}...")
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                trace = [float(x) for x in response.text.strip().split('\n')]
                all_data.append(trace)
        except Exception as e:
            print(f"Error downloading {file}: {e}")
    
    return all_data

def prepare_advanced_dataset(traces):
    records = []
    # PlanetLab data is collected every 5 minutes (288 records per day)
    for trace_idx, trace in enumerate(traces):
        for t, util in enumerate(trace):
            # Synthetic feature engineering to match our model structure
            # We assume each trace represents a 'task' or 'vm' aggregate
            hour = (t // 12) % 24
            day_of_week = (t // 288) % 7
            
            # Map PlanetLab utilization to our demand structure
            # Let's say CPU demand = util% of a 10-core system
            cpu_demand = (util / 100) * 10 
            ram_demand = cpu_demand * 1.5 + np.random.normal(0, 1) # Synthesize RAM based on CPU
            
            records.append({
                "num_tasks": 10, # Fixed for this specific trace mapping
                "cpu_per_task": round(cpu_demand / 10, 2),
                "ram_per_task": round(ram_demand / 10, 2),
                "cpu_demand": int(cpu_demand),
                "ram_demand": int(ram_demand),
                "hour": hour,
                "day_of_week": day_of_week
            })
            
    return pd.DataFrame(records)

if __name__ == "__main__":
    print("🚀 Starting Advanced ML Training with Real-world PlanetLab Traces...")
    
    traces = download_planetlab_data()
    if not traces:
        print("❌ Failed to download traces.")
    else:
        df = prepare_advanced_dataset(traces)
        df.to_csv("data/advanced_workload_history.csv", index=False)
        print(f"✅ Advanced dataset created with {len(df)} records.")
        
        # Train the model with this data
        predictor = WorkloadPredictor(algo="rf")
        predictor.train(data_path="data/advanced_workload_history.csv")
        
        detector = AnomalyDetector(method="isolation_forest")
        detector.train(data_path="data/advanced_workload_history.csv")
        
        print("🎉 Advanced Training Completed successfully!")
