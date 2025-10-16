from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from app.models import User, ParameterScenario, ParameterScenarioCreate
from app.auth import get_current_user, get_current_admin_user
from app.database import db

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])

@router.get("/", response_model=List[ParameterScenario])
async def get_scenarios(current_user: User = Depends(get_current_user)):
    return db.parameter_scenarios

@router.get("/{scenario_id}", response_model=ParameterScenario)
async def get_scenario(scenario_id: int, current_user: User = Depends(get_current_user)):
    for scenario in db.parameter_scenarios:
        if scenario.id == scenario_id:
            return scenario
    raise HTTPException(status_code=404, detail="Scenario not found")

@router.post("/", response_model=ParameterScenario)
async def create_scenario(
    scenario_data: ParameterScenarioCreate,
    current_user: User = Depends(get_current_admin_user)
):
    for existing in db.parameter_scenarios:
        if existing.scenario_name == scenario_data.scenario_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Scenario name already exists"
            )
    
    new_scenario = ParameterScenario(
        id=db.get_next_scenario_id(),
        scenario_name=scenario_data.scenario_name,
        description=scenario_data.description,
        target_service_level=scenario_data.target_service_level,
        transport_cost_coefficient=scenario_data.transport_cost_coefficient,
        holding_cost_coefficient=scenario_data.holding_cost_coefficient,
        shortage_cost_coefficient=scenario_data.shortage_cost_coefficient,
        min_transfer_quantity=scenario_data.min_transfer_quantity,
        max_solver_time=scenario_data.max_solver_time,
        solver_type=scenario_data.solver_type,
        solver_threads=scenario_data.solver_threads,
        gap_tolerance=scenario_data.gap_tolerance,
        created_by=current_user.id
    )
    
    db.parameter_scenarios.append(new_scenario)
    return new_scenario

@router.put("/{scenario_id}", response_model=ParameterScenario)
async def update_scenario(
    scenario_id: int,
    scenario_data: ParameterScenarioCreate,
    current_user: User = Depends(get_current_admin_user)
):
    for scenario in db.parameter_scenarios:
        if scenario.id == scenario_id:
            scenario.scenario_name = scenario_data.scenario_name
            scenario.description = scenario_data.description
            scenario.target_service_level = scenario_data.target_service_level
            scenario.transport_cost_coefficient = scenario_data.transport_cost_coefficient
            scenario.holding_cost_coefficient = scenario_data.holding_cost_coefficient
            scenario.shortage_cost_coefficient = scenario_data.shortage_cost_coefficient
            scenario.min_transfer_quantity = scenario_data.min_transfer_quantity
            scenario.max_solver_time = scenario_data.max_solver_time
            scenario.solver_type = scenario_data.solver_type
            scenario.solver_threads = scenario_data.solver_threads
            scenario.gap_tolerance = scenario_data.gap_tolerance
            from datetime import datetime
            scenario.updated_at = datetime.now()
            return scenario
    
    raise HTTPException(status_code=404, detail="Scenario not found")

@router.delete("/{scenario_id}")
async def delete_scenario(
    scenario_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    for idx, scenario in enumerate(db.parameter_scenarios):
        if scenario.id == scenario_id:
            if scenario.is_default:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot delete default scenario"
                )
            db.parameter_scenarios.pop(idx)
            return {"message": "Scenario deleted successfully"}
    
    raise HTTPException(status_code=404, detail="Scenario not found")

@router.post("/{scenario_id}/set-default")
async def set_default_scenario(
    scenario_id: int,
    current_user: User = Depends(get_current_admin_user)
):
    for scenario in db.parameter_scenarios:
        scenario.is_default = False
    
    for scenario in db.parameter_scenarios:
        if scenario.id == scenario_id:
            scenario.is_default = True
            return {"message": "Default scenario updated"}
    
    raise HTTPException(status_code=404, detail="Scenario not found")
