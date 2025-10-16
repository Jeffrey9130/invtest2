from typing import Dict, List, Tuple
import time
from app.database import db
from app.models import AlgorithmType, SolverStatus

class HeuristicEngine:
    def __init__(self, scenario_id: int):
        self.scenario_id = scenario_id
        self.scenario = self._load_scenario()
    
    def _load_scenario(self):
        for scenario in db.parameter_scenarios:
            if scenario.id == self.scenario_id:
                return scenario
        return db.parameter_scenarios[0] if db.parameter_scenarios else None
    
    def solve(self) -> Dict:
        start_time = time.time()
        
        target_service_level = self.scenario.target_service_level if self.scenario else 0.95
        transport_cost_coef = self.scenario.transport_cost_coefficient if self.scenario else 1.0
        holding_cost_coef = self.scenario.holding_cost_coefficient if self.scenario else 1.0
        shortage_cost_coef = self.scenario.shortage_cost_coefficient if self.scenario else 1.0
        min_transfer_qty = self.scenario.min_transfer_quantity if self.scenario else 10
        
        inventory_state = {}
        for inv in db.current_inventory:
            key = (inv.sku_code, inv.warehouse_code)
            inventory_state[key] = inv.current_quantity
        
        surplus_map = {}
        deficit_map = {}
        
        for inv in db.current_inventory:
            sku_code = inv.sku_code
            warehouse_code = inv.warehouse_code
            current_qty = inv.current_quantity
            
            demand_rec = next((d for d in db.demand_forecast 
                             if d.sku_code == sku_code and d.warehouse_code == warehouse_code), None)
            
            if demand_rec:
                demand = demand_rec.expected_demand
                safety_stock = demand * (1 - target_service_level)
                
                if current_qty > demand - safety_stock:
                    surplus = current_qty - int(demand - safety_stock)
                    if surplus > 0:
                        surplus_map[(sku_code, warehouse_code)] = surplus
                
                if current_qty < demand:
                    deficit = demand - current_qty
                    if deficit > 0:
                        deficit_map[(sku_code, warehouse_code)] = deficit
        
        transfer_opportunities = []
        
        for (sku_code, from_warehouse), surplus_qty in surplus_map.items():
            for (def_sku, to_warehouse), deficit_qty in deficit_map.items():
                if sku_code != def_sku:
                    continue
                
                transport_rec = next((t for t in db.transport_cost 
                                    if t.from_warehouse == from_warehouse and t.to_warehouse == to_warehouse), None)
                if not transport_rec:
                    continue
                
                unit_transport_cost = transport_rec.unit_cost * transport_cost_coef
                
                shortage_cost_rec = next((s for s in db.shortage_cost 
                                        if s.sku_code == sku_code and s.warehouse_code == to_warehouse), None)
                unit_shortage_cost = shortage_cost_rec.unit_cost if shortage_cost_rec else 1.0
                unit_shortage_cost *= shortage_cost_coef
                
                demand_rec = next((d for d in db.demand_forecast 
                                 if d.sku_code == sku_code and d.warehouse_code == to_warehouse), None)
                demand = demand_rec.expected_demand if demand_rec else 0
                
                urgency_score = (deficit_qty / demand) * unit_shortage_cost if demand > 0 else 0
                
                combined_score = unit_transport_cost - urgency_score
                
                transfer_opportunities.append({
                    "sku_code": sku_code,
                    "from_warehouse": from_warehouse,
                    "to_warehouse": to_warehouse,
                    "score": combined_score,
                    "unit_transport_cost": unit_transport_cost
                })
        
        transfer_opportunities.sort(key=lambda x: x["score"])
        
        transfers = []
        
        for opp in transfer_opportunities:
            sku_code = opp["sku_code"]
            from_warehouse = opp["from_warehouse"]
            to_warehouse = opp["to_warehouse"]
            
            available = surplus_map.get((sku_code, from_warehouse), 0)
            needed = deficit_map.get((sku_code, to_warehouse), 0)
            
            if available <= 0 or needed <= 0:
                continue
            
            transfer_qty = min(available, needed)
            
            if transfer_qty >= min_transfer_qty:
                transfers.append({
                    "sku_code": sku_code,
                    "from_warehouse": from_warehouse,
                    "to_warehouse": to_warehouse,
                    "quantity": transfer_qty,
                    "unit_transport_cost": opp["unit_transport_cost"],
                    "total_cost": transfer_qty * opp["unit_transport_cost"]
                })
                
                surplus_map[(sku_code, from_warehouse)] -= transfer_qty
                deficit_map[(sku_code, to_warehouse)] -= transfer_qty
                
                inventory_state[(sku_code, from_warehouse)] -= transfer_qty
                inventory_state[(sku_code, to_warehouse)] = inventory_state.get((sku_code, to_warehouse), 0) + transfer_qty
        
        total_transport_cost = sum(t["total_cost"] for t in transfers)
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
            
            for sku in db.sku_master:
                sku_code = sku.sku_code
                current_qty = inventory_state.get((sku_code, warehouse_code), 0)
                warehouse_total_inventory += current_qty
                
                demand_rec = next((d for d in db.demand_forecast 
                                 if d.sku_code == sku_code and d.warehouse_code == warehouse_code), None)
                
                if demand_rec:
                    demand = demand_rec.expected_demand
                    warehouse_total_demand += demand
                    total_demand += demand
                    
                    shortage_qty = max(0, demand - current_qty)
                    warehouse_shortage_qty += shortage_qty
                    
                    shortage_cost_rec = next((s for s in db.shortage_cost 
                                            if s.sku_code == sku_code and s.warehouse_code == warehouse_code), None)
                    unit_shortage_cost = shortage_cost_rec.unit_cost if shortage_cost_rec else 1.0
                    
                    shortage_cost = shortage_qty * unit_shortage_cost * shortage_cost_coef
                    warehouse_shortage += shortage_cost
                    total_shortage_cost += shortage_cost
                    
                    satisfied = min(current_qty, demand)
                    warehouse_satisfied += satisfied
                    total_satisfied_demand += satisfied
                    
                    ending_inventory = max(0, current_qty - demand)
                    
                    holding_cost_rec = next((h for h in db.holding_cost 
                                           if h.sku_code == sku_code and h.warehouse_code == warehouse_code), None)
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
        
        execution_time = time.time() - start_time
        
        return {
            "algorithm_type": AlgorithmType.HEURISTIC,
            "scenario_id": self.scenario_id,
            "scenario_name": self.scenario.scenario_name if self.scenario else "Unknown",
            "total_cost": total_transport_cost + total_shortage_cost + total_holding_cost,
            "transport_cost": total_transport_cost,
            "shortage_cost": total_shortage_cost,
            "holding_cost": total_holding_cost,
            "service_level": overall_service_level,
            "solver_status": SolverStatus.OPTIMAL,
            "execution_time": execution_time,
            "transfers": transfers,
            "warehouse_metrics": warehouse_metrics
        }
