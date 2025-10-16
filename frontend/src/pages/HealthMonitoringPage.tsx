import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export default function HealthMonitoringPage() {
  const [healthData, setHealthData] = useState<any[]>([]);

  useEffect(() => {
    const loadHealth = async () => {
      try {
        const data = await api.solver.getWarehouseHealth();
        setHealthData(data);
      } catch (error) {
        console.error('Failed to load health data:', error);
      }
    };
    loadHealth();
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'normal': return 'text-green-600';
      case 'warning': return 'text-yellow-600';
      case 'danger': return 'text-red-600';
      default: return 'text-gray-600';
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Warehouse Health Monitoring</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {healthData.map((warehouse) => (
          <Card key={warehouse.warehouse_code}>
            <CardHeader>
              <CardTitle className="flex justify-between">
                <span>{warehouse.warehouse_name}</span>
                <span className={getStatusColor(warehouse.health_status)}>
                  {warehouse.health_status === 'normal' && '🟢'}
                  {warehouse.health_status === 'warning' && '🟡'}
                  {warehouse.health_status === 'danger' && '🔴'}
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span>Health Score:</span>
                  <span className="font-bold">{warehouse.health_score}</span>
                </div>
                <div className="flex justify-between">
                  <span>Total Inventory:</span>
                  <span>{warehouse.total_inventory}</span>
                </div>
                <div className="flex justify-between">
                  <span>Total Demand:</span>
                  <span>{warehouse.total_demand}</span>
                </div>
                <div className="flex justify-between">
                  <span>Capacity Utilization:</span>
                  <span>{(warehouse.capacity_utilization * 100).toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                  <span>Risk SKUs:</span>
                  <span>{warehouse.risk_sku_count} / {warehouse.total_sku_count}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
