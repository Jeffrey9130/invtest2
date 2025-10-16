from typing import Dict, List, Tuple
from app.database import db
from app.models import AlgorithmType, SolverStatus

class BaselineEngine:
    def __init__(self, scenario_id: int):
        self.scenario_id = scenario_id
        self.scenario = self._load_scenario()
    
    def _load_scenario(self):
        for scenario in db.parameter_scenarios:
            if scenario.id == self.scenario_id:
                return scenario
        return db.parameter_scenarios[0] if db.parameter_scenarios else None
    
    def solve(self) -> Dict:
        shortage_cost_coef = self.scenario.shortage_cost_coefficient if self.scenario else 1.0
        holding_cost_coef = self.scenario.holding_cost_coefficient if self.scenario else 1.0
        
        total_shortage_cost = 0.0
        total_holding_cost = 0.0
        total_satisfied_demand = 0.0
        total_demand = 0.0
        
        warehouse_metrics = []
        
        warehouses = {w.warehouse_code: w for w in db.warehouse_master}
        
        for warehouse_code in warehouses:
            warehouse = warehouses[warehouse_code]
            warehouse_shortage = 0.0
            warehouse_holding = 0.0
            warehouse_total_inventory = 0
            warehouse_total_demand = 0
            warehouse_shortage_qty = 0
            warehouse_satisfied = 0
            
            for inv in db.current_inventory:
                if inv.warehouse_code == warehouse_code:
                    warehouse_total_inventory += inv.current_quantity
                    
                    demand_rec = next((d for d in db.demand_forecast 
                                     if d.sku_code == inv.sku_code and d.warehouse_code == warehouse_code), None)
                    
                    if demand_rec:
                        demand = demand_rec.expected_demand
                        warehouse_total_demand += demand
                        total_demand += demand
                        
                        shortage_qty = max(0, demand - inv.current_quantity)
                        warehouse_shortage_qty += shortage_qty
                        
                        shortage_cost_rec = next((s for s in db.shortage_cost 
                                                if s.sku_code == inv.sku_code and s.warehouse_code == warehouse_code), None)
                        unit_shortage_cost = shortage_cost_rec.unit_cost if shortage_cost_rec else 1.0
                        
                        shortage_cost = shortage_qty * unit_shortage_cost * shortage_cost_coef
                        warehouse_shortage += shortage_cost
                        total_shortage_cost += shortage_cost
                        
                        satisfied = min(inv.current_quantity, demand)
                        warehouse_satisfied += satisfied
                        total_satisfied_demand += satisfied
                        
                        ending_inventory = max(0, inv.current_quantity - demand)
                        
                        holding_cost_rec = next((h for h in db.holding_cost 
                                               if h.sku_code == inv.sku_code and h.warehouse_code == warehouse_code), None)
                        unit_holding_cost = holding_cost_rec.unit_cost if holding_cost_rec else 0.1
                        
                        holding_cost = ending_inventory * unit_holding_cost * holding_cost_coef
                        warehouse_holding += holding_cost
                        total_holding_cost += holding_cost
            
            capacity_rec = next((c for c in db.warehouse_capacity if c.warehouse_code == warehouse_code), None)
            max_capacity = capacity_rec.max_capacity if capacity_rec else 10000
            capacity_utilization = warehouse_total_inventory / max_capacity if max_capacity > 0 else 0
            
            service_level = warehouse_satisfied / warehouse_total_demand if warehouse_total_demand > 0 else 1.0
            
            warehouse_metrics.append({
                "warehouse_code": warehouse_code,
                "warehouse_name": warehouse.warehouse_name,
                "total_inventory": warehouse_total_inventory,
                "total_demand": warehouse_total_demand,
                "shortage_quantity": warehouse_shortage_qty,
                "service_level": service_level,
                "capacity_utilization": capacity_utilization,
                "shortage_cost": warehouse_shortage,
                "holding_cost": warehouse_holding
            })
        
        overall_service_level = total_satisfied_demand / total_demand if total_demand > 0 else 1.0
        
        return {
            "algorithm_type": AlgorithmType.BASELINE,
            "scenario_id": self.scenario_id,
            "scenario_name": self.scenario.scenario_name if self.scenario else "Unknown",
            "total_cost": total_shortage_cost + total_holding_cost,
            "transport_cost": 0.0,
            "shortage_cost": total_shortage_cost,
            "holding_cost": total_holding_cost,
            "service_level": overall_service_level,
            "solver_status": SolverStatus.OPTIMAL,
            "transfers": [],
            "warehouse_metrics": warehouse_metrics
        }
