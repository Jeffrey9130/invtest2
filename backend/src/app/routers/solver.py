from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from typing import List
from datetime import datetime
import time
from app.models import User, SolutionHistory, AlgorithmType
from app.auth import get_current_user
from app.database import db
from app.engines.baseline import BaselineEngine
from app.engines.heuristic import HeuristicEngine
from app.engines.milp import MILPEngine
import os

router = APIRouter(prefix="/api/solver", tags=["solver"])

@router.post("/solve")
async def solve(
    algorithm: AlgorithmType,
    scenario_id: int,
    current_user: User = Depends(get_current_user)
):
    start_time = time.time()
    
    solution_id = db.get_next_solution_id()
    
    try:
        if algorithm == AlgorithmType.BASELINE:
            engine = BaselineEngine(scenario_id)
            result = engine.solve()
        elif algorithm == AlgorithmType.HEURISTIC:
            engine = HeuristicEngine(scenario_id)
            result = engine.solve()
        elif algorithm == AlgorithmType.MILP:
            engine = MILPEngine(scenario_id, solution_id)
            result = engine.solve()
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid algorithm type"
            )
        
        execution_time = result.get('execution_time', time.time() - start_time)
        
        solution = SolutionHistory(
            id=solution_id,
            algorithm_type=result['algorithm_type'],
            scenario_id=result.get('scenario_id'),
            scenario_name=result.get('scenario_name'),
            total_cost=result['total_cost'],
            transport_cost=result['transport_cost'],
            shortage_cost=result['shortage_cost'],
            holding_cost=result['holding_cost'],
            service_level=result['service_level'],
            solver_status=result['solver_status'],
            execution_time=execution_time,
            model_file_lp=result.get('model_file_lp'),
            model_file_mps=result.get('model_file_mps'),
            num_variables=result.get('num_variables'),
            num_constraints=result.get('num_constraints'),
            transfers=result['transfers'],
            warehouse_metrics=result['warehouse_metrics'],
            created_by=current_user.id
        )
        
        db.solution_history.append(solution)
        
        return solution.model_dump()
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Solver error: {str(e)}"
        )

@router.get("/history")
async def get_solution_history(current_user: User = Depends(get_current_user)):
    solutions = sorted(db.solution_history, key=lambda x: x.created_at, reverse=True)
    return [s.model_dump() for s in solutions]

@router.get("/history/{solution_id}")
async def get_solution(solution_id: int, current_user: User = Depends(get_current_user)):
    for solution in db.solution_history:
        if solution.id == solution_id:
            return solution.model_dump()
    raise HTTPException(status_code=404, detail="Solution not found")

@router.delete("/history/{solution_id}")
async def delete_solution(solution_id: int, current_user: User = Depends(get_current_user)):
    for idx, solution in enumerate(db.solution_history):
        if solution.id == solution_id:
            db.solution_history.pop(idx)
            return {"message": "Solution deleted successfully"}
    raise HTTPException(status_code=404, detail="Solution not found")

@router.get("/history/{solution_id}/download-model")
async def download_model(
    solution_id: int,
    format: str,
    current_user: User = Depends(get_current_user)
):
    for solution in db.solution_history:
        if solution.id == solution_id:
            if solution.algorithm_type != AlgorithmType.MILP:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Model files are only available for MILP solutions"
                )
            
            if format == "lp":
                file_path = solution.model_file_lp
            elif format == "mps":
                file_path = solution.model_file_mps
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid format. Use 'lp' or 'mps'"
                )
            
            if not file_path or not os.path.exists(file_path):
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Model file not found"
                )
            
            return FileResponse(
                path=file_path,
                filename=f"model_{solution_id}.{format}",
                media_type="application/octet-stream"
            )
    
    raise HTTPException(status_code=404, detail="Solution not found")

@router.get("/compare")
async def compare_solutions(
    solution_ids: str,
    current_user: User = Depends(get_current_user)
):
    ids = [int(id.strip()) for id in solution_ids.split(',')]
    solutions = []
    
    for solution_id in ids:
        for solution in db.solution_history:
            if solution.id == solution_id:
                solutions.append(solution.model_dump())
                break
    
    if len(solutions) != len(ids):
        raise HTTPException(
            status_code=404,
            detail="One or more solutions not found"
        )
    
    return solutions

@router.get("/warehouse-health")
async def get_warehouse_health(current_user: User = Depends(get_current_user)):
    warehouse_health = []
    
    warehouses = {w.warehouse_code: w for w in db.warehouse_master}
    
    for warehouse_code in warehouses:
        warehouse = warehouses[warehouse_code]
        
        total_inventory = 0
        total_demand = 0
        risk_sku_count = 0
        total_sku_count = 0
        sufficiency_sum = 0.0
        sku_details = []
        
        for sku in db.sku_master:
            sku_code = sku.sku_code
            
            inv_rec = next((i for i in db.current_inventory 
                          if i.sku_code == sku_code and i.warehouse_code == warehouse_code), None)
            current_qty = inv_rec.current_quantity if inv_rec else 0
            
            dem_rec = next((d for d in db.demand_forecast 
                          if d.sku_code == sku_code and d.warehouse_code == warehouse_code), None)
            demand = dem_rec.expected_demand if dem_rec else 0
            
            if current_qty > 0 or demand > 0:
                total_inventory += current_qty
                total_demand += demand
                total_sku_count += 1
                
                sufficiency = current_qty / demand if demand > 0 else 1.0
                sufficiency_sum += sufficiency
                
                if sufficiency < 1.0:
                    risk_sku_count += 1
                
                sku_details.append({
                    "sku_code": sku_code,
                    "sku_name": sku.sku_name,
                    "current_inventory": current_qty,
                    "expected_demand": demand,
                    "sufficiency": sufficiency
                })
        
        if total_inventory == 0:
            health_score = 0
            health_status = "danger"
        elif total_demand == 0:
            health_score = 100
            health_status = "normal"
        else:
            risk_sku_ratio_score = (1 - (risk_sku_count / total_sku_count)) * 40 if total_sku_count > 0 else 40
            
            avg_sufficiency = sufficiency_sum / total_sku_count if total_sku_count > 0 else 1.0
            avg_sufficiency_score = min(avg_sufficiency, 1.0) * 50
            
            capacity_rec = next((c for c in db.warehouse_capacity if c.warehouse_code == warehouse_code), None)
            max_capacity = capacity_rec.max_capacity if capacity_rec else 10000
            
            if total_inventory == 0:
                capacity_score = 10
            elif max_capacity == 0:
                capacity_score = 10
            else:
                utilization = total_inventory / max_capacity
                if utilization <= 0.8:
                    capacity_score = 10
                elif utilization <= 0.95:
                    capacity_score = (0.95 - utilization) / 0.15 * 10
                else:
                    capacity_score = 0
            
            health_score = risk_sku_ratio_score + avg_sufficiency_score + capacity_score
            
            if health_score > 80:
                health_status = "normal"
            elif health_score >= 60:
                health_status = "warning"
            else:
                health_status = "danger"
        
        capacity_rec = next((c for c in db.warehouse_capacity if c.warehouse_code == warehouse_code), None)
        max_capacity = capacity_rec.max_capacity if capacity_rec else 10000
        capacity_utilization = total_inventory / max_capacity if max_capacity > 0 else 0
        
        warehouse_health.append({
            "warehouse_code": warehouse_code,
            "warehouse_name": warehouse.warehouse_name,
            "warehouse_location": warehouse.warehouse_location,
            "total_inventory": total_inventory,
            "total_demand": total_demand,
            "capacity_utilization": capacity_utilization,
            "health_score": round(health_score, 2),
            "health_status": health_status,
            "risk_sku_count": risk_sku_count,
            "total_sku_count": total_sku_count,
            "sku_details": sku_details
        })
    
    return warehouse_health
