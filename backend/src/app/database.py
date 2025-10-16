from datetime import datetime
from typing import List, Optional, Dict
from app.models import (
    User, SKUMaster, WarehouseMaster, CurrentInventory, DemandForecast,
    TransportCost, HoldingCost, ShortageCost, WarehouseCapacity,
    BusinessRule, ParameterScenario, SolutionHistory, UserRole, WarehouseType, WarehouseStatus
)

class InMemoryDatabase:
    def __init__(self):
        self.users: List[User] = []
        self.sku_master: List[SKUMaster] = []
        self.warehouse_master: List[WarehouseMaster] = []
        self.current_inventory: List[CurrentInventory] = []
        self.demand_forecast: List[DemandForecast] = []
        self.transport_cost: List[TransportCost] = []
        self.holding_cost: List[HoldingCost] = []
        self.shortage_cost: List[ShortageCost] = []
        self.warehouse_capacity: List[WarehouseCapacity] = []
        self.business_rules: List[BusinessRule] = []
        self.parameter_scenarios: List[ParameterScenario] = []
        self.solution_history: List[SolutionHistory] = []
        self._user_id_counter = 1
        self._business_rule_id_counter = 1
        self._scenario_id_counter = 1
        self._solution_id_counter = 1
        self._initialize_preset_data()
    
    def _initialize_preset_data(self):
        admin_user = User(
            id=self._user_id_counter,
            email="admin@example.com",
            role=UserRole.ADMIN,
            hashed_password="$2b$12$l3izzfqGA5GoANDEH6XBtefoQRIBnV6O.oS8YQV6EwKMrL7EEJ972",
            created_at=datetime.now()
        )
        self.users.append(admin_user)
        self._user_id_counter += 1
        
        regular_user = User(
            id=self._user_id_counter,
            email="user@example.com",
            role=UserRole.USER,
            hashed_password="$2b$12$BcDvdpJbOl4TcelczN5CC.lY1hRAF/OoDcm44Ne.IwjNlj019D67i",
            created_at=datetime.now()
        )
        self.users.append(regular_user)
        self._user_id_counter += 1
        
        warehouses = [
            WarehouseMaster(
                warehouse_code="W01",
                warehouse_name="Beijing Warehouse",
                warehouse_type=WarehouseType.CENTRAL,
                warehouse_address="Beijing Chaoyang District",
                warehouse_location="Beijing",
                longitude=116.4074,
                latitude=39.9042,
                status=WarehouseStatus.ACTIVE
            ),
            WarehouseMaster(
                warehouse_code="W02",
                warehouse_name="Shanghai Warehouse",
                warehouse_type=WarehouseType.REGIONAL,
                warehouse_address="Shanghai Pudong District",
                warehouse_location="Shanghai",
                longitude=121.4737,
                latitude=31.2304,
                status=WarehouseStatus.ACTIVE
            ),
            WarehouseMaster(
                warehouse_code="W03",
                warehouse_name="Guangzhou Warehouse",
                warehouse_type=WarehouseType.REGIONAL,
                warehouse_address="Guangzhou Tianhe District",
                warehouse_location="Guangzhou",
                longitude=113.2644,
                latitude=23.1291,
                status=WarehouseStatus.ACTIVE
            )
        ]
        self.warehouse_master.extend(warehouses)
        
        skus = [
            SKUMaster(sku_code="SKU001", sku_name="Product A", sku_description="High demand product"),
            SKUMaster(sku_code="SKU002", sku_name="Product B", sku_description="Medium demand product"),
            SKUMaster(sku_code="SKU003", sku_name="Product C", sku_description="Low demand product"),
            SKUMaster(sku_code="SKU004", sku_name="Product D", sku_description="Seasonal product"),
            SKUMaster(sku_code="SKU005", sku_name="Product E", sku_description="Overstocked product"),
            SKUMaster(sku_code="SKU006", sku_name="Product F", sku_description="Regular product")
        ]
        self.sku_master.extend(skus)
        
        inventories = [
            CurrentInventory(sku_code="SKU001", warehouse_code="W01", current_quantity=100),
            CurrentInventory(sku_code="SKU001", warehouse_code="W02", current_quantity=50),
            CurrentInventory(sku_code="SKU001", warehouse_code="W03", current_quantity=30),
            CurrentInventory(sku_code="SKU002", warehouse_code="W01", current_quantity=200),
            CurrentInventory(sku_code="SKU002", warehouse_code="W02", current_quantity=80),
            CurrentInventory(sku_code="SKU002", warehouse_code="W03", current_quantity=0),
            CurrentInventory(sku_code="SKU003", warehouse_code="W01", current_quantity=50),
            CurrentInventory(sku_code="SKU003", warehouse_code="W02", current_quantity=150),
            CurrentInventory(sku_code="SKU003", warehouse_code="W03", current_quantity=100),
            CurrentInventory(sku_code="SKU004", warehouse_code="W01", current_quantity=0),
            CurrentInventory(sku_code="SKU004", warehouse_code="W02", current_quantity=20),
            CurrentInventory(sku_code="SKU004", warehouse_code="W03", current_quantity=10),
            CurrentInventory(sku_code="SKU005", warehouse_code="W01", current_quantity=500),
            CurrentInventory(sku_code="SKU005", warehouse_code="W02", current_quantity=300),
            CurrentInventory(sku_code="SKU005", warehouse_code="W03", current_quantity=200),
            CurrentInventory(sku_code="SKU006", warehouse_code="W01", current_quantity=150),
            CurrentInventory(sku_code="SKU006", warehouse_code="W02", current_quantity=100),
            CurrentInventory(sku_code="SKU006", warehouse_code="W03", current_quantity=120),
        ]
        self.current_inventory.extend(inventories)
        
        demands = [
            DemandForecast(sku_code="SKU001", warehouse_code="W01", expected_demand=80, forecast_accuracy=0.9),
            DemandForecast(sku_code="SKU001", warehouse_code="W02", expected_demand=120, forecast_accuracy=0.85),
            DemandForecast(sku_code="SKU001", warehouse_code="W03", expected_demand=60, forecast_accuracy=0.88),
            DemandForecast(sku_code="SKU002", warehouse_code="W01", expected_demand=150, forecast_accuracy=0.92),
            DemandForecast(sku_code="SKU002", warehouse_code="W02", expected_demand=100, forecast_accuracy=0.87),
            DemandForecast(sku_code="SKU002", warehouse_code="W03", expected_demand=80, forecast_accuracy=0.85),
            DemandForecast(sku_code="SKU003", warehouse_code="W01", expected_demand=40, forecast_accuracy=0.91),
            DemandForecast(sku_code="SKU003", warehouse_code="W02", expected_demand=60, forecast_accuracy=0.89),
            DemandForecast(sku_code="SKU003", warehouse_code="W03", expected_demand=50, forecast_accuracy=0.86),
            DemandForecast(sku_code="SKU004", warehouse_code="W01", expected_demand=100, forecast_accuracy=0.8),
            DemandForecast(sku_code="SKU004", warehouse_code="W02", expected_demand=50, forecast_accuracy=0.82),
            DemandForecast(sku_code="SKU004", warehouse_code="W03", expected_demand=30, forecast_accuracy=0.83),
            DemandForecast(sku_code="SKU005", warehouse_code="W01", expected_demand=100, forecast_accuracy=0.93),
            DemandForecast(sku_code="SKU005", warehouse_code="W02", expected_demand=80, forecast_accuracy=0.91),
            DemandForecast(sku_code="SKU005", warehouse_code="W03", expected_demand=60, forecast_accuracy=0.89),
            DemandForecast(sku_code="SKU006", warehouse_code="W01", expected_demand=120, forecast_accuracy=0.9),
            DemandForecast(sku_code="SKU006", warehouse_code="W02", expected_demand=90, forecast_accuracy=0.88),
            DemandForecast(sku_code="SKU006", warehouse_code="W03", expected_demand=100, forecast_accuracy=0.87),
        ]
        self.demand_forecast.extend(demands)
        
        transport_costs = [
            TransportCost(from_warehouse="W01", to_warehouse="W02", unit_cost=5.0),
            TransportCost(from_warehouse="W01", to_warehouse="W03", unit_cost=8.0),
            TransportCost(from_warehouse="W02", to_warehouse="W01", unit_cost=5.0),
            TransportCost(from_warehouse="W02", to_warehouse="W03", unit_cost=6.0),
            TransportCost(from_warehouse="W03", to_warehouse="W01", unit_cost=8.0),
            TransportCost(from_warehouse="W03", to_warehouse="W02", unit_cost=6.0),
        ]
        self.transport_cost.extend(transport_costs)
        
        holding_costs = []
        for sku in skus:
            for warehouse in warehouses:
                holding_costs.append(
                    HoldingCost(sku_code=sku.sku_code, warehouse_code=warehouse.warehouse_code, unit_cost=0.1)
                )
        self.holding_cost.extend(holding_costs)
        
        shortage_costs = []
        for sku in skus:
            for warehouse in warehouses:
                shortage_costs.append(
                    ShortageCost(sku_code=sku.sku_code, warehouse_code=warehouse.warehouse_code, unit_cost=1.0)
                )
        self.shortage_cost.extend(shortage_costs)
        
        capacities = [
            WarehouseCapacity(warehouse_code="W01", max_capacity=2000),
            WarehouseCapacity(warehouse_code="W02", max_capacity=1500),
            WarehouseCapacity(warehouse_code="W03", max_capacity=1200),
        ]
        self.warehouse_capacity.extend(capacities)
        
        default_scenario = ParameterScenario(
            id=self._scenario_id_counter,
            scenario_name="Default Scenario",
            description="Default parameter configuration",
            target_service_level=0.95,
            transport_cost_coefficient=1.0,
            holding_cost_coefficient=1.0,
            shortage_cost_coefficient=1.0,
            min_transfer_quantity=10,
            max_solver_time=10,
            solver_type="SCIP",
            solver_threads=4,
            gap_tolerance=0.01,
            is_default=True,
            created_by=1
        )
        self.parameter_scenarios.append(default_scenario)
        self._scenario_id_counter += 1
    
    def get_next_user_id(self) -> int:
        user_id = self._user_id_counter
        self._user_id_counter += 1
        return user_id
    
    def get_next_business_rule_id(self) -> int:
        rule_id = self._business_rule_id_counter
        self._business_rule_id_counter += 1
        return rule_id
    
    def get_next_scenario_id(self) -> int:
        scenario_id = self._scenario_id_counter
        self._scenario_id_counter += 1
        return scenario_id
    
    def get_next_solution_id(self) -> int:
        solution_id = self._solution_id_counter
        self._solution_id_counter += 1
        return solution_id
    
    def reset_data(self):
        self.sku_master = []
        self.warehouse_master = []
        self.current_inventory = []
        self.demand_forecast = []
        self.transport_cost = []
        self.holding_cost = []
        self.shortage_cost = []
        self.warehouse_capacity = []

db = InMemoryDatabase()
