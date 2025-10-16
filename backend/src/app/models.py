from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, EmailStr
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    USER = "user"

class WarehouseType(str, Enum):
    CENTRAL = "central"
    REGIONAL = "regional"
    LOCAL = "local"

class WarehouseStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"

class AlgorithmType(str, Enum):
    BASELINE = "baseline"
    HEURISTIC = "heuristic"
    MILP = "milp"

class SolverStatus(str, Enum):
    OPTIMAL = "optimal"
    FEASIBLE = "feasible"
    INFEASIBLE = "infeasible"
    TIMEOUT = "timeout"
    ERROR = "error"

class User(BaseModel):
    id: int
    email: str
    phone: Optional[str] = None
    role: UserRole = UserRole.USER
    hashed_password: str
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class UserCreate(BaseModel):
    email: EmailStr
    phone: Optional[str] = None
    password: str
    role: Optional[UserRole] = UserRole.USER

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class SKUMaster(BaseModel):
    sku_code: str
    sku_name: str
    sku_description: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class WarehouseMaster(BaseModel):
    warehouse_code: str
    warehouse_name: str
    warehouse_type: WarehouseType
    warehouse_address: str
    warehouse_location: str
    longitude: float
    latitude: float
    status: WarehouseStatus = WarehouseStatus.ACTIVE
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class CurrentInventory(BaseModel):
    sku_code: str
    warehouse_code: str
    current_quantity: int
    last_count_time: datetime = Field(default_factory=datetime.now)

class DemandForecast(BaseModel):
    sku_code: str
    warehouse_code: str
    expected_demand: int
    forecast_accuracy: Optional[float] = None

class TransportCost(BaseModel):
    from_warehouse: str
    to_warehouse: str
    unit_cost: float
    updated_at: datetime = Field(default_factory=datetime.now)

class HoldingCost(BaseModel):
    sku_code: str
    warehouse_code: str
    unit_cost: float
    updated_at: datetime = Field(default_factory=datetime.now)

class ShortageCost(BaseModel):
    sku_code: str
    warehouse_code: str
    unit_cost: float
    updated_at: datetime = Field(default_factory=datetime.now)

class WarehouseCapacity(BaseModel):
    warehouse_code: str
    max_capacity: int
    updated_at: datetime = Field(default_factory=datetime.now)

class BusinessRule(BaseModel):
    id: int
    rule_name: str
    rule_type: str
    from_warehouse: Optional[str] = None
    to_warehouse: Optional[str] = None
    sku_code: Optional[str] = None
    max_quantity: Optional[int] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.now)

class ParameterScenario(BaseModel):
    id: int
    scenario_name: str
    description: Optional[str] = None
    target_service_level: float = 0.95
    transport_cost_coefficient: float = 1.0
    holding_cost_coefficient: float = 1.0
    shortage_cost_coefficient: float = 1.0
    min_transfer_quantity: int = 10
    max_solver_time: int = 10
    solver_type: str = "SCIP"
    solver_threads: int = 4
    gap_tolerance: float = 0.01
    is_default: bool = False
    created_by: int
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class ParameterScenarioCreate(BaseModel):
    scenario_name: str
    description: Optional[str] = None
    target_service_level: float = 0.95
    transport_cost_coefficient: float = 1.0
    holding_cost_coefficient: float = 1.0
    shortage_cost_coefficient: float = 1.0
    min_transfer_quantity: int = 10
    max_solver_time: int = 10
    solver_type: str = "SCIP"
    solver_threads: int = 4
    gap_tolerance: float = 0.01

class SolutionHistory(BaseModel):
    id: int
    algorithm_type: AlgorithmType
    scenario_id: Optional[int] = None
    scenario_name: Optional[str] = None
    total_cost: float
    transport_cost: float
    shortage_cost: float
    holding_cost: float
    service_level: float
    solver_status: SolverStatus
    execution_time: float
    model_file_lp: Optional[str] = None
    model_file_mps: Optional[str] = None
    num_variables: Optional[int] = None
    num_constraints: Optional[int] = None
    transfers: List[Dict[str, Any]] = []
    warehouse_metrics: List[Dict[str, Any]] = []
    created_by: int
    created_at: datetime = Field(default_factory=datetime.now)

class TransferPlan(BaseModel):
    sku_code: str
    from_warehouse: str
    to_warehouse: str
    quantity: int
    unit_transport_cost: float
    total_cost: float

class WarehouseMetrics(BaseModel):
    warehouse_code: str
    warehouse_name: str
    total_inventory: int
    total_demand: int
    shortage_quantity: int
    service_level: float
    capacity_utilization: float
    health_score: float
    health_status: str

class DataUploadResponse(BaseModel):
    success: bool
    message: str
    errors: List[str] = []
    warnings: List[str] = []
    records_imported: Dict[str, int] = {}
