import { useEffect, useState } from 'react';
import { api } from '../lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export default function DashboardPage() {
  const [stats, setStats] = useState({ skus: 0, warehouses: 0, inventory: 0 });

  useEffect(() => {
    const loadStats = async () => {
      try {
        const [skus, warehouses, inventory] = await Promise.all([
          api.data.getSkuMaster(),
          api.data.getWarehouseMaster(),
          api.data.getCurrentInventory(),
        ]);
        setStats({
          skus: skus.length,
          warehouses: warehouses.length,
          inventory: inventory.reduce((sum: number, inv: any) => sum + inv.current_quantity, 0),
        });
      } catch (error) {
        console.error('Failed to load stats:', error);
      }
    };
    loadStats();
  }, []);

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Dashboard</h2>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle>Total SKUs</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats.skus}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Total Warehouses</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats.warehouses}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Total Inventory</CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-3xl font-bold">{stats.inventory}</p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
