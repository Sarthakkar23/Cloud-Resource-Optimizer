import os
import joblib
import numpy as np
from typing import List, Dict, Tuple
from models import VMInstance, Task, InstanceType, TaskStatus, CloudProvider

class ResourceAllocator:
    def __init__(self):
        self.vms: List[VMInstance] = []
        self.history = []

    def add_vm(self, vm_type: InstanceType, region="US-East", provider=CloudProvider.AWS):
        # Base Costs per Provider
        provider_base = {
            CloudProvider.AWS: 1.0,
            CloudProvider.AZURE: 0.95, # 5% cheaper baseline
            CloudProvider.GCP: 0.90    # 10% cheaper baseline
        }
        
        costs = {
            InstanceType.SMALL: {"cpu": 2, "ram": 4, "cost": 0.05, "eff": 1.2},
            InstanceType.MEDIUM: {"cpu": 4, "ram": 8, "cost": 0.10, "eff": 1.0},
            InstanceType.LARGE: {"cpu": 8, "ram": 16, "cost": 0.20, "eff": 0.8}
        }
        
        # Regional multipliers
        multiplier = 1.2 if region == "Asia-South" else 1.0
        
        config = costs[vm_type]
        vm = VMInstance(
            type=vm_type, 
            provider=provider,
            cpu_capacity=config["cpu"], 
            ram_capacity=config["ram"], 
            cost_per_hour=config["cost"] * multiplier * provider_base[provider],
            region=region,
            energy_efficiency=config["eff"]
        )
        self.vms.append(vm)
        return vm

    def _calculate_task_cost(self, vm: VMInstance, task: Task) -> float:
        # Cost = (Task resources / VM resources) * VM cost * (Duration / 3600)
        cpu_share = task.cpu_required / vm.cpu_capacity
        ram_share = task.ram_required / vm.ram_capacity
        duration_factor = task.duration / 3600
        return ((cpu_share + ram_share) / 2) * vm.cost_per_hour * duration_factor

    def allocate_task(self, task: Task, strategy="best_fit") -> bool:
        selected_vm = None
        if strategy == "first_fit":
            for vm in self.vms:
                if vm.cpu_available >= task.cpu_required and vm.ram_available >= task.ram_required:
                    selected_vm = vm
                    break
        elif strategy == "best_fit":
            best_vm = None
            min_remaining = float('inf')
            for vm in self.vms:
                if vm.cpu_available >= task.cpu_required and vm.ram_available >= task.ram_required:
                    remaining = (vm.cpu_available - task.cpu_required) + (vm.ram_available - task.ram_required)
                    if remaining < min_remaining:
                        min_remaining = remaining
                        best_vm = vm
            selected_vm = best_vm
        
        if selected_vm:
            selected_vm.cpu_usage += task.cpu_required
            selected_vm.ram_usage += task.ram_required
            task.cost = self._calculate_task_cost(selected_vm, task)
            task.status = TaskStatus.RUNNING
            selected_vm.tasks.append(task)
            task.assigned_vm_id = selected_vm.id
            return True
        
        task.status = TaskStatus.FAILED
        return False

    def simulate_fault(self, vm_id: str):
        for i, vm in enumerate(self.vms):
            if vm.id == vm_id:
                reallocated_tasks = vm.tasks
                del self.vms[i]
                print(f"VM {vm_id} failed. Attempting reallocation of {len(reallocated_tasks)} tasks.")
                for task in reallocated_tasks:
                    task.assigned_vm_id = None
                    task.status = TaskStatus.PENDING
                    self.allocate_task(task)
                return True
        return False

    def get_metrics(self) -> dict:
        import numpy as np # Ensure numpy is available
        total_cpu = sum(vm.cpu_capacity for vm in self.vms)
        total_ram = sum(vm.ram_capacity for vm in self.vms)
        used_cpu = sum(vm.cpu_usage for vm in self.vms)
        used_ram = sum(vm.ram_usage for vm in self.vms)
        
        cpu_util = (used_cpu / total_cpu * 100) if total_cpu > 0 else 0
        ram_util = (used_ram / total_ram * 100) if total_ram > 0 else 0
        
        # Resource wastage: unused capacity on active VMs
        wastage_cpu = total_cpu - used_cpu
        wastage_ram = total_ram - used_ram
        wastage_percent = ((wastage_cpu / total_cpu + wastage_ram / total_ram) / 2 * 100) if total_cpu > 0 and total_ram > 0 else 0
        
        total_task_allocated_cost = sum(task.cost for vm in self.vms for task in vm.tasks)
        total_vm_hourly_cost = sum(vm.cost_per_hour for vm in self.vms)
        
        # QoS & Provisioning Analytics
        sla_violations = 0
        provisioning_pressure = 0
        for vm in self.vms:
            u = (vm.cpu_usage / vm.cpu_capacity) if vm.cpu_capacity > 0 else 0
            if u > 0.90: # 90% is the critical threshold for Under-provisioning
                sla_violations += 1
            provisioning_pressure = max(provisioning_pressure, u * 100)

        sla_score = max(0, 100 - (sla_violations / len(self.vms) * 100)) if self.vms else 100
        
        # Elite Metrics: Energy and Carbon
        total_power_w = 0
        total_co2_kg = 0
        region_intensity = {"US-East": 0.4, "Asia-South": 0.7, "EU-West": 0.3}
        for vm in self.vms:
            max_power = 50 if vm.type == InstanceType.SMALL else (100 if vm.type == InstanceType.MEDIUM else 200)
            usage_factor = (vm.cpu_usage / vm.cpu_capacity) if vm.cpu_capacity > 0 else 0
            power_w = (max_power * 0.4 + max_power * 0.6 * usage_factor) * vm.energy_efficiency
            total_power_w += power_w
            total_co2_kg += (power_w / 1000) * 1.0 * region_intensity.get(vm.region, 0.5)

        return {
            "total_vms": len(self.vms),
            "cpu_utilization": cpu_util,
            "ram_utilization": ram_util,
            "wastage_percentage": wastage_percent,
            "total_vm_cost": total_vm_hourly_cost,
            "total_task_allocated_cost": total_task_allocated_cost,
            "total_power_watts": total_power_w,
            "total_co2_emissions_kg": total_co2_kg,
            "sla_compliance": sla_score,
            "provisioning_pressure": provisioning_pressure
        }

    def arbitrage_optimize(self):
        import numpy as np
        # Simulated logic: AWS prices fluctuate +20%, Azure -10%, GCP steady
        # AI would decide to move new tasks to the cheapest provider
        current_rates = {
            CloudProvider.AWS: 1.0 + np.random.uniform(-0.1, 0.25),
            CloudProvider.AZURE: 0.95 + np.random.uniform(-0.15, 0.05),
            CloudProvider.GCP: 0.90 + np.random.uniform(-0.05, 0.05)
        }
        best_provider = min(current_rates, key=current_rates.get)
        return best_provider, current_rates

class AdvisoryEngine:
    def __init__(self, allocator):
        self.allocator = allocator

    def generate_advisory(self, predicted_cpu, predicted_ram):
        """
        Analyzes current vs predicted load to generate financial/capacity warnings.
        """
        metrics = self.allocator.get_metrics()
        current_cpu_cap = sum(vm.cpu_capacity for vm in self.allocator.vms)
        current_ram_cap = sum(vm.ram_capacity for vm in self.allocator.vms)
        
        utilization = metrics['cpu_utilization']
        warnings = []
        recommendations = []
        potential_savings = 0.0

        # 1. Capacity Exhaustion Warning
        if predicted_cpu > current_cpu_cap * 0.85:
            severity = "🔴 CRITICAL" if predicted_cpu >= current_cpu_cap else "🟠 WARNING"
            time_to_full = "IMMEDIATE" if predicted_cpu >= current_cpu_cap else "~30-60 mins"
            warnings.append({
                "type": "CAPACITY_CRUNCH",
                "severity": severity,
                "msg": f"Predicted demand ({predicted_cpu:.1f} cores) will exceed 85% of your current fleet ({current_cpu_cap} cores).",
                "eta": time_to_full
            })
            
            # Suggesting Reserved Instances (Pre-emption)
            on_demand_cost = (predicted_cpu / 4) * 0.15 # Approx cost per hour
            reserved_cost = on_demand_cost * 0.6 # 40% discount
            savings = on_demand_cost - reserved_cost
            potential_savings += savings
            
            recommendations.append({
                "action": "Pre-purchase Reserved Instances",
                "benefit": f"Save ~${savings:.2f}/hr by avoiding On-Demand price spikes during peak load.",
                "urgency": "High"
            })

        # 2. Over-provisioning (Under-utilization) Warning
        if predicted_cpu < current_cpu_cap * 0.3 and len(self.allocator.vms) > 1:
            warnings.append({
                "type": "BUDGET_LEAK",
                "severity": "🟡 OPTIMIZATION",
                "msg": f"Predicted demand ({predicted_cpu:.1f} cores) is only {predicted_cpu/current_cpu_cap*100:.1f}% of capacity. You are paying for idle resources.",
                "eta": "IMMEDIATE"
            })
            
            savings = (current_cpu_cap - (predicted_cpu * 1.5)) / 4 * 0.10 # Estimating savings from removing excess MEDIUMs
            
            recommendations.append({
                "action": "Scale Down Fleet",
                "benefit": f"Save ~${max(0, savings):.2f}/hr by decommissioning 1 or more underutilized nodes.",
                "urgency": "Medium"
            })

        # 3. Multi-Cloud Arbitrage Advisory
        best_p, rates = self.allocator.arbitrage_optimize()
        current_provider = self.allocator.vms[0].provider if self.allocator.vms else CloudProvider.AWS
        
        if best_p != current_provider:
            diff = rates[current_provider] - rates[best_p]
            if diff > 0.15: # 15% price difference
                warnings.append({
                    "type": "PRICE_ANOMALY",
                    "severity": "🔵 OPTIMIZATION",
                    "msg": f"{best_p.value} is currently {diff*100:.1f}% cheaper than your primary provider ({current_provider.value}).",
                    "eta": "NOW"
                })
                recommendations.append({
                    "action": f"Route new workloads to {best_p.value}",
                    "benefit": f"Immediate cost reduction of {diff*100:.1f}% on operational expenses.",
                    "urgency": "Medium"
                })

        return {
            "warnings": warnings,
            "recommendations": recommendations,
            "potential_savings": potential_savings,
            "current_util": utilization,
            "predicted_util": (predicted_cpu / current_cpu_cap * 100) if current_cpu_cap > 0 else 0
        }

from ml_models import DQNAgent

class SmartAllocator(ResourceAllocator):
    def __init__(self, predictor_algo="xgboost", anomaly_method="isolation_forest"):
        super().__init__()
        self.predictor_algo = predictor_algo
        self.advisory = AdvisoryEngine(self)
        try:
            self.cpu_predictor = joblib.load(f"models/cpu_predictor_{predictor_algo}.joblib")
            self.ram_predictor = joblib.load(f"models/ram_predictor_{predictor_algo}.joblib")
            self.explainer = None
            if os.path.exists(f"models/explainer_cpu_{predictor_algo}.joblib"):
                self.explainer = joblib.load(f"models/explainer_cpu_{predictor_algo}.joblib")
            
            if anomaly_method == "isolation_forest":
                self.anomaly_detector = joblib.load("models/anomaly_detector_if.joblib")
            else:
                self.anomaly_detector = joblib.load("models/anomaly_detector_z.joblib")
            self.anomaly_method = anomaly_method
        except:
            self.cpu_predictor = None
            self.ram_predictor = None
            self.anomaly_detector = None
            self.anomaly_method = anomaly_method

        self.dqn_agent = DQNAgent()
        self.dqn_agent.load()

    def predict_demand(self, num_tasks, cpu_per_task, ram_per_task, hour, day_of_week):
        if not self.cpu_predictor:
            return 0, 0
        # For simplicity, using dummy lag/rolling for now in real-time
        # In production, these would be retrieved from history
        cpu_lag_1 = 10 
        cpu_rolling_3 = 12
        X = np.array([[num_tasks, cpu_per_task, ram_per_task, hour, day_of_week, cpu_lag_1, cpu_rolling_3]])
        return self.cpu_predictor.predict(X)[0], self.ram_predictor.predict(X)[0]

    def allocate_task_dqn(self, task: Task):
        metrics = self.get_metrics()
        state = [task.cpu_required, task.ram_required, metrics['cpu_utilization']]
        action = self.dqn_agent.choose_action(state)
        
        vm_types = [InstanceType.SMALL, InstanceType.MEDIUM, InstanceType.LARGE]
        preferred_type = vm_types[action]
        
        # RL Logic
        success = False
        for vm in self.vms:
            if vm.type == preferred_type and vm.cpu_available >= task.cpu_required and vm.ram_available >= task.ram_required:
                success = self.allocate_task(task, strategy="best_fit")
                break
        
        if not success:
            success = self.allocate_task(task, strategy="best_fit")
            
        # Learn from outcome
        reward = (metrics['cpu_utilization'] / 100) - (task.cost * 5) if success else -1
        next_metrics = self.get_metrics()
        next_state = [task.cpu_required, task.ram_required, next_metrics['cpu_utilization']]
        self.dqn_agent.memory.append((state, action, reward, next_state, False))
        self.dqn_agent.learn()
        
        return success

class AutoScaler:
    def __init__(self, allocator: ResourceAllocator):
        self.allocator = allocator

    def scale_resources(self, predicted_cpu, predicted_ram):
        current_cpu_capacity = sum(vm.cpu_capacity for vm in self.allocator.vms)
        current_ram_capacity = sum(vm.ram_capacity for vm in self.allocator.vms)
        
        target_cpu = predicted_cpu * 1.2
        target_ram = predicted_ram * 1.2
        
        # Scale Up
        while current_cpu_capacity < target_cpu or current_ram_capacity < target_ram:
            # AI Logic: Choose VM size based on gap
            cpu_gap = target_cpu - current_cpu_capacity
            if cpu_gap > 4:
                vm_type = InstanceType.LARGE
            elif cpu_gap > 2:
                vm_type = InstanceType.MEDIUM
            else:
                vm_type = InstanceType.SMALL
                
            vm = self.allocator.add_vm(vm_type)
            current_cpu_capacity += vm.cpu_capacity
            current_ram_capacity += vm.ram_capacity
            print(f"Auto-scaled UP: Added VM {vm.id} ({vm_type.value})")

    def scale_down(self):
        # Scale Down: Remove underutilized VMs (util < 10% and no tasks)
        removed = 0
        for i in range(len(self.allocator.vms) - 1, -1, -1):
            vm = self.allocator.vms[i]
            if vm.cpu_usage == 0 and vm.ram_usage == 0 and len(self.allocator.vms) > 1:
                del self.allocator.vms[i]
                removed += 1
        if removed:
            print(f"Auto-scaled DOWN: Removed {removed} idle VMs")
        return removed
