import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

def generate_workload_data(num_records=100000, filename="data/workload_history.csv"):
    np.random.seed(42)
    start_time = datetime.now() - timedelta(days=14)
    
    timestamps = [start_time + timedelta(minutes=10*i) for i in range(num_records)]
    
    cpu_demands = []
    ram_demands = []
    num_tasks_list = []
    avg_cpu_list = []
    avg_ram_list = []
    
    for i in range(num_records):
        hour = timestamps[i].hour
        # Base task count pattern
        base_tasks = 5 + 10 * np.sin(np.pi * (hour - 6) / 12) + 5
        num_tasks = max(1, int(base_tasks + np.random.normal(0, 2)))
        
        # Avg resources per task
        avg_cpu = 1 + abs(np.random.normal(0.5, 0.2))
        avg_ram = 2 + abs(np.random.normal(1.0, 0.5))
        
        # Total demand calculation
        cpu_val = num_tasks * avg_cpu
        ram_val = num_tasks * avg_ram
        
        # Noise & Spikes
        if np.random.random() > 0.97:
            cpu_val *= 2
            ram_val *= 1.8
            
        num_tasks_list.append(num_tasks)
        avg_cpu_list.append(round(avg_cpu, 2))
        avg_ram_list.append(round(avg_ram, 2))
        cpu_demands.append(int(cpu_val))
        ram_demands.append(int(ram_val))
        
    df = pd.DataFrame({
        "timestamp": timestamps,
        "num_tasks": num_tasks_list,
        "cpu_per_task": avg_cpu_list,
        "ram_per_task": avg_ram_list,
        "cpu_demand": cpu_demands,
        "ram_demand": ram_demands,
        "hour": [t.hour for t in timestamps],
        "day_of_week": [t.weekday() for t in timestamps]
    })
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    df.to_csv(filename, index=False)
    print(f"Realistic data saved to {filename}")
    return df

if __name__ == "__main__":
    generate_workload_data()
