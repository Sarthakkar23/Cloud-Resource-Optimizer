import uuid
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional

class InstanceType(Enum):
    SMALL = "Small"
    MEDIUM = "Medium"
    LARGE = "Large"

class CloudProvider(Enum):
    AWS = "AWS"
    AZURE = "Azure"
    GCP = "GCP"

@dataclass
class VMInstance:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    type: InstanceType = InstanceType.SMALL
    provider: CloudProvider = CloudProvider.AWS
    cpu_capacity: int = 2  # cores
    ram_capacity: int = 4  # GB
    cost_per_hour: float = 0.05
    cpu_usage: int = 0
    ram_usage: int = 0
    region: str = "US-East"
    energy_efficiency: float = 1.0 # 1.0 = baseline, lower is better (less power)
    tasks: List['Task'] = field(default_factory=list)
    health_score: float = 100.0 # 0 to 100, 100 is healthy
    temperature: float = 45.0 # Celsius, 45 is baseline
    error_rate: float = 0.0 # Percentage of internal hardware errors

    @property
    def cpu_available(self) -> int:
        return self.cpu_capacity - self.cpu_usage

    @property
    def ram_available(self) -> int:
        return self.ram_capacity - self.ram_usage

class TaskStatus(Enum):
    PENDING = "Pending"
    RUNNING = "Running"
    COMPLETED = "Completed"
    FAILED = "Failed"

@dataclass
class Task:
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    cpu_required: int = 1
    ram_required: int = 1
    duration: int = 60  # seconds
    priority: int = 1  # 1 (low) to 5 (high)
    status: TaskStatus = TaskStatus.PENDING
    assigned_vm_id: Optional[str] = None
    cost: float = 0.0
