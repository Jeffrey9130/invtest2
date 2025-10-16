from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import StreamingResponse
from typing import List
import pandas as pd
import io
from datetime import datetime
from app.models import (
    User, SKUMaster, WarehouseMaster, CurrentInventory, DemandForecast,
    TransportCost, HoldingCost, ShortageCost, WarehouseCapacity, DataUploadResponse
)
from app.auth import get_current_user, get_current_admin_user
from app.database import db

router = APIRouter(prefix="/api/data", tags=["data"])

CHINA_CITIES_COORDS = {
    "Beijing": (116.4074, 39.9042),
    "Shanghai": (121.4737, 31.2304),
    "Guangzhou": (113.2644, 23.1291),
    "Shenzhen": (114.0579, 22.5431),
    "Chengdu": (104.0668, 30.5728),
    "Hangzhou": (120.1551, 30.2741),
    "Wuhan": (114.3055, 30.5931),
    "Xi'an": (108.9398, 34.3416),
    "Chongqing": (106.5516, 29.5630),
    "Tianjin": (117.2010, 39.0842),
}

@router.get("/sku-master")
async def get_sku_master(current_user: User = Depends(get_current_user)):
    return [sku.model_dump() for sku in db.sku_master]

@router.get("/warehouse-master")
async def get_warehouse_master(current_user: User = Depends(get_current_user)):
    return [wh.model_dump() for wh in db.warehouse_master]

@router.get("/current-inventory")
async def get_current_inventory(current_user: User = Depends(get_current_user)):
    return [inv.model_dump() for inv in db.current_inventory]

@router.get("/demand-forecast")
async def get_demand_forecast(current_user: User = Depends(get_current_user)):
    return [dem.model_dump() for dem in db.demand_forecast]

@router.get("/transport-cost")
async def get_transport_cost(current_user: User = Depends(get_current_user)):
    return [tc.model_dump() for tc in db.transport_cost]

@router.get("/holding-cost")
async def get_holding_cost(current_user: User = Depends(get_current_user)):
    return [hc.model_dump() for hc in db.holding_cost]

@router.get("/shortage-cost")
async def get_shortage_cost(current_user: User = Depends(get_current_user)):
    return [sc.model_dump() for sc in db.shortage_cost]

@router.get("/warehouse-capacity")
async def get_warehouse_capacity(current_user: User = Depends(get_current_user)):
    return [cap.model_dump() for cap in db.warehouse_capacity]

@router.post("/upload", response_model=DataUploadResponse)
async def upload_data(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_admin_user)
):
    if not file.filename.endswith('.xlsx'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File format error: Only .xlsx format Excel files are supported"
        )
    
    contents = await file.read()
    file_size_mb = len(contents) / (1024 * 1024)
    if file_size_mb > 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeded: File size is {file_size_mb:.2f}MB, exceeds 10MB limit"
        )
    
    try:
        excel_file = pd.ExcelFile(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File format error: Unable to read Excel file - {str(e)}"
        )
    
    errors = []
    warnings = []
    records_imported = {}
    
    new_sku_master = []
    new_warehouse_master = []
    new_current_inventory = []
    new_demand_forecast = []
    new_transport_cost = []
    new_holding_cost = []
    new_shortage_cost = []
    new_warehouse_capacity = []
    
    sheet_mapping = {
        'SKU Master Data': 'sku_master',
        'Warehouse Master Data': 'warehouse_master',
        'Current Inventory': 'current_inventory',
        'Demand Forecast': 'demand_forecast',
        'Transport Cost': 'transport_cost',
        'Holding Cost': 'holding_cost',
        'Shortage Cost': 'shortage_cost',
        'Warehouse Capacity': 'warehouse_capacity'
    }
    
    if 'SKU Master Data' in excel_file.sheet_names or 'sku_master' in excel_file.sheet_names:
        try:
            sheet_name = 'SKU Master Data' if 'SKU Master Data' in excel_file.sheet_names else 'sku_master'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            required_cols = ['sku_code', 'sku_name']
            for col in required_cols:
                if col not in df.columns:
                    errors.append(f"Sheet 'SKU Master Data' missing required column: {col}")
                    
            if not errors:
                seen_skus = set()
                for idx, row in df.iterrows():
                    sku_code = str(row['sku_code']).strip()
                    if sku_code in seen_skus:
                        errors.append(f"Duplicate data: SKU code '{sku_code}' appears multiple times in 'SKU Master Data'")
                        break
                    seen_skus.add(sku_code)
                    
                    new_sku_master.append(SKUMaster(
                        sku_code=sku_code,
                        sku_name=str(row['sku_name']).strip(),
                        sku_description=str(row.get('sku_description', '')).strip() if pd.notna(row.get('sku_description')) else None
                    ))
                records_imported['sku_master'] = len(new_sku_master)
        except Exception as e:
            errors.append(f"Error processing SKU Master Data: {str(e)}")
    
    if 'Warehouse Master Data' in excel_file.sheet_names or 'warehouse_master' in excel_file.sheet_names:
        try:
            sheet_name = 'Warehouse Master Data' if 'Warehouse Master Data' in excel_file.sheet_names else 'warehouse_master'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            required_cols = ['warehouse_code', 'warehouse_name', 'warehouse_location']
            for col in required_cols:
                if col not in df.columns:
                    errors.append(f"Sheet 'Warehouse Master Data' missing required column: {col}")
            
            if not errors:
                seen_warehouses = set()
                for idx, row in df.iterrows():
                    wh_code = str(row['warehouse_code']).strip()
                    if wh_code in seen_warehouses:
                        errors.append(f"Duplicate data: Warehouse code '{wh_code}' appears multiple times")
                        break
                    seen_warehouses.add(wh_code)
                    
                    location = str(row['warehouse_location']).strip()
                    if location not in CHINA_CITIES_COORDS:
                        errors.append(f"Data validation failed: Warehouse location '{location}' is not a valid China mainland city")
                        break
                    
                    lon = row.get('longitude', CHINA_CITIES_COORDS[location][0])
                    lat = row.get('latitude', CHINA_CITIES_COORDS[location][1])
                    
                    if pd.isna(lon) or pd.isna(lat):
                        lon, lat = CHINA_CITIES_COORDS[location]
                    
                    from app.models import WarehouseType, WarehouseStatus
                    new_warehouse_master.append(WarehouseMaster(
                        warehouse_code=wh_code,
                        warehouse_name=str(row['warehouse_name']).strip(),
                        warehouse_type=WarehouseType(row.get('warehouse_type', 'regional')),
                        warehouse_address=str(row.get('warehouse_address', '')).strip(),
                        warehouse_location=location,
                        longitude=float(lon),
                        latitude=float(lat),
                        status=WarehouseStatus.ACTIVE
                    ))
                records_imported['warehouse_master'] = len(new_warehouse_master)
        except Exception as e:
            errors.append(f"Error processing Warehouse Master Data: {str(e)}")
    
    if 'Current Inventory' in excel_file.sheet_names or 'current_inventory' in excel_file.sheet_names:
        try:
            sheet_name = 'Current Inventory' if 'Current Inventory' in excel_file.sheet_names else 'current_inventory'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_current_inventory.append(CurrentInventory(
                    sku_code=str(row['sku_code']).strip(),
                    warehouse_code=str(row['warehouse_code']).strip(),
                    current_quantity=int(row['current_quantity'])
                ))
            records_imported['current_inventory'] = len(new_current_inventory)
        except Exception as e:
            errors.append(f"Error processing Current Inventory: {str(e)}")
    
    if 'Demand Forecast' in excel_file.sheet_names or 'demand_forecast' in excel_file.sheet_names:
        try:
            sheet_name = 'Demand Forecast' if 'Demand Forecast' in excel_file.sheet_names else 'demand_forecast'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_demand_forecast.append(DemandForecast(
                    sku_code=str(row['sku_code']).strip(),
                    warehouse_code=str(row['warehouse_code']).strip(),
                    expected_demand=int(row['expected_demand']),
                    forecast_accuracy=float(row.get('forecast_accuracy', 0.9)) if pd.notna(row.get('forecast_accuracy')) else None
                ))
            records_imported['demand_forecast'] = len(new_demand_forecast)
        except Exception as e:
            errors.append(f"Error processing Demand Forecast: {str(e)}")
    
    if 'Transport Cost' in excel_file.sheet_names or 'transport_cost' in excel_file.sheet_names:
        try:
            sheet_name = 'Transport Cost' if 'Transport Cost' in excel_file.sheet_names else 'transport_cost'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_transport_cost.append(TransportCost(
                    from_warehouse=str(row['from_warehouse']).strip(),
                    to_warehouse=str(row['to_warehouse']).strip(),
                    unit_cost=float(row['unit_cost'])
                ))
            records_imported['transport_cost'] = len(new_transport_cost)
        except Exception as e:
            errors.append(f"Error processing Transport Cost: {str(e)}")
    
    if 'Holding Cost' in excel_file.sheet_names or 'holding_cost' in excel_file.sheet_names:
        try:
            sheet_name = 'Holding Cost' if 'Holding Cost' in excel_file.sheet_names else 'holding_cost'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_holding_cost.append(HoldingCost(
                    sku_code=str(row['sku_code']).strip(),
                    warehouse_code=str(row['warehouse_code']).strip(),
                    unit_cost=float(row['unit_cost'])
                ))
            records_imported['holding_cost'] = len(new_holding_cost)
        except Exception as e:
            errors.append(f"Error processing Holding Cost: {str(e)}")
    
    if 'Shortage Cost' in excel_file.sheet_names or 'shortage_cost' in excel_file.sheet_names:
        try:
            sheet_name = 'Shortage Cost' if 'Shortage Cost' in excel_file.sheet_names else 'shortage_cost'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_shortage_cost.append(ShortageCost(
                    sku_code=str(row['sku_code']).strip(),
                    warehouse_code=str(row['warehouse_code']).strip(),
                    unit_cost=float(row['unit_cost'])
                ))
            records_imported['shortage_cost'] = len(new_shortage_cost)
        except Exception as e:
            errors.append(f"Error processing Shortage Cost: {str(e)}")
    
    if 'Warehouse Capacity' in excel_file.sheet_names or 'warehouse_capacity' in excel_file.sheet_names:
        try:
            sheet_name = 'Warehouse Capacity' if 'Warehouse Capacity' in excel_file.sheet_names else 'warehouse_capacity'
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            
            for idx, row in df.iterrows():
                new_warehouse_capacity.append(WarehouseCapacity(
                    warehouse_code=str(row['warehouse_code']).strip(),
                    max_capacity=int(row['max_capacity'])
                ))
            records_imported['warehouse_capacity'] = len(new_warehouse_capacity)
        except Exception as e:
            errors.append(f"Error processing Warehouse Capacity: {str(e)}")
    
    if errors:
        return DataUploadResponse(
            success=False,
            message="Upload failed due to errors",
            errors=errors,
            warnings=warnings,
            records_imported={}
        )
    
    if new_sku_master:
        db.sku_master = new_sku_master
    if new_warehouse_master:
        db.warehouse_master = new_warehouse_master
    if new_current_inventory:
        db.current_inventory = new_current_inventory
    if new_demand_forecast:
        db.demand_forecast = new_demand_forecast
    if new_transport_cost:
        db.transport_cost = new_transport_cost
    if new_holding_cost:
        db.holding_cost = new_holding_cost
    if new_shortage_cost:
        db.shortage_cost = new_shortage_cost
    if new_warehouse_capacity:
        db.warehouse_capacity = new_warehouse_capacity
    
    return DataUploadResponse(
        success=True,
        message="Data uploaded successfully",
        errors=[],
        warnings=warnings,
        records_imported=records_imported
    )

@router.get("/download-template")
async def download_template(current_user: User = Depends(get_current_user)):
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        sku_df = pd.DataFrame({
            'sku_code': ['SKU001'],
            'sku_name': ['Product A'],
            'sku_description': ['Example product']
        })
        sku_df.to_excel(writer, sheet_name='SKU Master Data', index=False)
        
        wh_df = pd.DataFrame({
            'warehouse_code': ['W01'],
            'warehouse_name': ['Beijing Warehouse'],
            'warehouse_type': ['central'],
            'warehouse_address': ['Beijing Chaoyang District'],
            'warehouse_location': ['Beijing'],
            'longitude': [116.4074],
            'latitude': [39.9042]
        })
        wh_df.to_excel(writer, sheet_name='Warehouse Master Data', index=False)
        
        inv_df = pd.DataFrame({
            'sku_code': ['SKU001'],
            'warehouse_code': ['W01'],
            'current_quantity': [100]
        })
        inv_df.to_excel(writer, sheet_name='Current Inventory', index=False)
        
        dem_df = pd.DataFrame({
            'sku_code': ['SKU001'],
            'warehouse_code': ['W01'],
            'expected_demand': [80],
            'forecast_accuracy': [0.9]
        })
        dem_df.to_excel(writer, sheet_name='Demand Forecast', index=False)
        
        tc_df = pd.DataFrame({
            'from_warehouse': ['W01'],
            'to_warehouse': ['W02'],
            'unit_cost': [5.0]
        })
        tc_df.to_excel(writer, sheet_name='Transport Cost', index=False)
        
        hc_df = pd.DataFrame({
            'sku_code': ['SKU001'],
            'warehouse_code': ['W01'],
            'unit_cost': [0.1]
        })
        hc_df.to_excel(writer, sheet_name='Holding Cost', index=False)
        
        sc_df = pd.DataFrame({
            'sku_code': ['SKU001'],
            'warehouse_code': ['W01'],
            'unit_cost': [1.0]
        })
        sc_df.to_excel(writer, sheet_name='Shortage Cost', index=False)
        
        cap_df = pd.DataFrame({
            'warehouse_code': ['W01'],
            'max_capacity': [2000]
        })
        cap_df.to_excel(writer, sheet_name='Warehouse Capacity', index=False)
    
    output.seek(0)
    
    return StreamingResponse(
        io.BytesIO(output.getvalue()),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={"Content-Disposition": "attachment; filename=data_template.xlsx"}
    )

@router.get("/export")
async def export_data(current_user: User = Depends(get_current_user)):
    output = io.BytesIO()
    
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        if db.sku_master:
            sku_df = pd.DataFrame([s.model_dump() for s in db.sku_master])
            sku_df.to_excel(writer, sheet_name='SKU Master Data', index=False)
        
        if db.warehouse_master:
            wh_df = pd.DataFrame([w.model_dump() for w in db.warehouse_master])
            wh_df.to_excel(writer, sheet_name='Warehouse Master Data', index=False)
        
        if db.current_inventory:
            inv_df = pd.DataFrame([i.model_dump() for i in db.current_inventory])
            inv_df.to_excel(writer, sheet_name='Current Inventory', index=False)
        
        if db.demand_forecast:
            dem_df = pd.DataFrame([d.model_dump() for d in db.demand_forecast])
            dem_df.to_excel(writer, sheet_name='Demand Forecast', index=False)
        
        if db.transport_cost:
            tc_df = pd.DataFrame([t.model_dump() for t in db.transport_cost])
            tc_df.to_excel(writer, sheet_name='Transport Cost', index=False)
        
        if db.holding_cost:
            hc_df = pd.DataFrame([h.model_dump() for h in db.holding_cost])
            hc_df.to_excel(writer, sheet_name='Holding Cost', index=False)
        
        if db.shortage_cost:
            sc_df = pd.DataFrame([s.model_dump() for s in db.shortage_cost])
            sc_df.to_excel(writer, sheet_name='Shortage Cost', index=False)
        
        if db.warehouse_capacity:
            cap_df = pd.DataFrame([c.model_dump() for c in db.warehouse_capacity])
            cap_df.to_excel(writer, sheet_name='Warehouse Capacity', index=False)
    
    output.seek(0)
    
    return StreamingResponse(
        io.BytesIO(output.getvalue()),
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={"Content-Disposition": f"attachment; filename=inventory_data_{datetime.now().strftime('%Y%m%d')}.xlsx"}
    )
