from typing import Dict, List
import time
import os
from ortools.linear_solver import pywraplp
from app.database import db
from app.models import AlgorithmType, SolverStatus

class MILPEngine:
    def __init__(self, scenario_id: int, solution_id: int):
        self.scenario_id = scenario_id
        self.solution_id = solution_id
        self.scenario = self._load_scenario()
        self.model_dir = "/home/ubuntu/inventory-allocation-assistant/backend/data/models"
    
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
        max_solver_time = self.scenario.max_solver_time if self.scenario else 10
        
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            solver = pywraplp.Solver.CreateSolver('GLOP')
        
        skus = [s.sku_code for s in db.sku_master]
        warehouses = [w.warehouse_code for w in db.warehouse_master]
        
        inventory_map = {}
        for inv in db.current_inventory:
            inventory_map[(inv.sku_code, inv.warehouse_code)] = inv.current_quantity
        
        demand_map = {}
        for dem in db.demand_forecast:
            demand_map[(dem.sku_code, dem.warehouse_code)] = dem.expected_demand
        
        transport_cost_map = {}
        for tc in db.transport_cost:
            transport_cost_map[(tc.from_warehouse, tc.to_warehouse)] = tc.unit_cost
        
        holding_cost_map = {}
        for hc in db.holding_cost:
            holding_cost_map[(hc.sku_code, hc.warehouse_code)] = hc.unit_cost
        
        shortage_cost_map = {}
        for sc in db.shortage_cost:
            shortage_cost_map[(sc.sku_code, sc.warehouse_code)] = sc.unit_cost
        
        capacity_map = {}
        for cap in db.warehouse_capacity:
            capacity_map[cap.warehouse_code] = cap.max_capacity
        
        transfer_qty = {}
        is_transfer = {}
        ending_inventory = {}
        shortage_qty = {}
        
        BIG_M = 100000
        
        for s in skus:
            for i in warehouses:
                for j in warehouses:
                    if i != j and (i, j) in transport_cost_map:
                        transfer_qty[(s, i, j)] = solver.IntVar(0, BIG_M, f'transfer_{s}_{i}_{j}')
                        is_transfer[(s, i, j)] = solver.BoolVar(f'is_transfer_{s}_{i}_{j}')
        
        for s in skus:
            for w in warehouses:
                ending_inventory[(s, w)] = solver.IntVar(0, BIG_M, f'ending_inv_{s}_{w}')
                shortage_qty[(s, w)] = solver.IntVar(0, BIG_M, f'shortage_{s}_{w}')
        
        for s in skus:
            for w in warehouses:
                current_inv = inventory_map.get((s, w), 0)
                demand = demand_map.get((s, w), 0)
                
                inflow = solver.Sum([transfer_qty.get((s, i, w), 0) for i in warehouses if i != w])
                outflow = solver.Sum([transfer_qty.get((s, w, j), 0) for j in warehouses if j != w])
                
                solver.Add(ending_inventory[(s, w)] == current_inv + inflow - outflow - demand + shortage_qty[(s, w)])
        
        for s in skus:
            for w in warehouses:
                demand = demand_map.get((s, w), 0)
                max_shortage = demand * (1 - target_service_level)
                solver.Add(shortage_qty[(s, w)] <= max_shortage)
        
        for w in warehouses:
            if w in capacity_map:
                total_inv = solver.Sum([ending_inventory[(s, w)] for s in skus])
                solver.Add(total_inv <= capacity_map[w])
        
        for s in skus:
            for i in warehouses:
                for j in warehouses:
                    if i != j and (s, i, j) in transfer_qty:
                        solver.Add(transfer_qty[(s, i, j)] >= min_transfer_qty * is_transfer[(s, i, j)])
                        solver.Add(transfer_qty[(s, i, j)] <= BIG_M * is_transfer[(s, i, j)])
        
        transport_cost_expr = solver.Sum([
            transfer_qty[(s, i, j)] * transport_cost_map[(i, j)] * transport_cost_coef
            for s in skus for i in warehouses for j in warehouses
            if i != j and (s, i, j) in transfer_qty and (i, j) in transport_cost_map
        ])
        
        shortage_cost_expr = solver.Sum([
            shortage_qty[(s, w)] * shortage_cost_map.get((s, w), 1.0) * shortage_cost_coef
            for s in skus for w in warehouses
        ])
        
        holding_cost_expr = solver.Sum([
            ending_inventory[(s, w)] * holding_cost_map.get((s, w), 0.1) * holding_cost_coef
            for s in skus for w in warehouses
        ])
        
        objective = transport_cost_expr + shortage_cost_expr + holding_cost_expr
        solver.Minimize(objective)
        
        solver.SetTimeLimit(max_solver_time * 1000)
        
        lp_file = os.path.join(self.model_dir, f"model_{self.solution_id}.lp")
        mps_file = os.path.join(self.model_dir, f"model_{self.solution_id}.mps")
        
        try:
            solver.ExportModelAsLpFormat(lp_file)
            solver.ExportModelAsMpsFormat(mps_file)
        except Exception as e:
            lp_file = None
            mps_file = None
        
        status = solver.Solve()
        
        if status == pywraplp.Solver.OPTIMAL:
            solver_status = SolverStatus.OPTIMAL
        elif status == pywraplp.Solver.FEASIBLE:
            solver_status = SolverStatus.FEASIBLE
        elif status == pywraplp.Solver.INFEASIBLE:
            solver_status = SolverStatus.INFEASIBLE
        else:
            solver_status = SolverStatus.ERROR
        
        transfers = []
        if status in [pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE]:
            for s in skus:
                for i in warehouses:
                    for j in warehouses:
                        if i != j and (s, i, j) in transfer_qty:
                            qty = transfer_qty[(s, i, j)].solution_value()
                            if qty >= 1:
                                unit_cost = transport_cost_map.get((i, j), 0) * transport_cost_coef
                                transfers.append({
                                    "sku_code": s,
                                    "from_warehouse": i,
                                    "to_warehouse": j,
                                    "quantity": int(qty),
                                    "unit_transport_cost": unit_cost,
                                    "total_cost": int(qty) * unit_cost
                                })
        
        warehouse_metrics = []
        warehouses_dict = {w.warehouse_code: w for w in db.warehouse_master}
        
        total_satisfied_demand = 0.0
        total_demand = 0.0
        
        for warehouse_code in warehouses:
            warehouse = warehouses_dict[warehouse_code]
            warehouse_total_inventory = 0
            warehouse_total_demand = 0
            warehouse_shortage_qty = 0
            warehouse_satisfied = 0
            
            for s in skus:
                if (s, warehouse_code) in ending_inventory:
                    warehouse_total_inventory += int(ending_inventory[(s, warehouse_code)].solution_value())
                
                demand = demand_map.get((s, warehouse_code), 0)
                warehouse_total_demand += demand
                total_demand += demand
                
                shortage = int(shortage_qty[(s, warehouse_code)].solution_value()) if (s, warehouse_code) in shortage_qty else 0
                warehouse_shortage_qty += shortage
                
                satisfied = demand - shortage
                warehouse_satisfied += satisfied
                total_satisfied_demand += satisfied
            
            max_capacity = capacity_map.get(warehouse_code, 10000)
            capacity_utilization = warehouse_total_inventory / max_capacity if max_capacity > 0 else 0
            
            service_level = warehouse_satisfied / warehouse_total_demand if warehouse_total_demand > 0 else 1.0
            
            warehouse_metrics.append({
                "warehouse_code": warehouse_code,
                "warehouse_name": warehouse.warehouse_name,
                "total_inventory": warehouse_total_inventory,
                "total_demand": warehouse_total_demand,
                "shortage_quantity": warehouse_shortage_qty,
                "service_level": service_level,
                "capacity_utilization": capacity_utilization
            })
        
        overall_service_level = total_satisfied_demand / total_demand if total_demand > 0 else 1.0
        
        execution_time = time.time() - start_time
        
        total_cost = solver.Objective().Value() if status in [pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE] else 0
        
        return {
            "algorithm_type": AlgorithmType.MILP,
            "scenario_id": self.scenario_id,
            "scenario_name": self.scenario.scenario_name if self.scenario else "Unknown",
            "total_cost": total_cost,
            "transport_cost": sum(t["total_cost"] for t in transfers),
            "shortage_cost": 0.0,
            "holding_cost": 0.0,
            "service_level": overall_service_level,
            "solver_status": solver_status,
            "execution_time": execution_time,
            "model_file_lp": lp_file,
            "model_file_mps": mps_file,
            "num_variables": solver.NumVariables(),
            "num_constraints": solver.NumConstraints(),
            "transfers": transfers,
            "warehouse_metrics": warehouse_metrics
        }
