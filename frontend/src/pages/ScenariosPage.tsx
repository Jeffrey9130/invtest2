import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export default function ScenariosPage({ userRole }: { userRole: string }) {
  const [scenarios, setScenarios] = useState<any[]>([]);

  useEffect(() => {
    loadScenarios();
  }, []);

  const loadScenarios = async () => {
    try {
      const data = await api.scenarios.getAll();
      setScenarios(data);
    } catch (error) {
      console.error('Failed to load scenarios:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Parameter Scenarios</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {scenarios.map((scenario) => (
          <Card key={scenario.id}>
            <CardHeader>
              <CardTitle className="flex justify-between">
                <span>{scenario.scenario_name}</span>
                {scenario.is_default && <span className="text-sm text-blue-600">Default</span>}
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2 text-sm">
                <p className="text-gray-600">{scenario.description}</p>
                <div className="grid grid-cols-2 gap-2 mt-4">
                  <div>
                    <span className="text-gray-500">Service Level:</span>
                    <span className="ml-2 font-medium">{(scenario.target_service_level * 100).toFixed(0)}%</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Min Transfer:</span>
                    <span className="ml-2 font-medium">{scenario.min_transfer_quantity}</span>
                  </div>
                  <div>
                    <span className="text-gray-500">Max Solver Time:</span>
                    <span className="ml-2 font-medium">{scenario.max_solver_time}s</span>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
