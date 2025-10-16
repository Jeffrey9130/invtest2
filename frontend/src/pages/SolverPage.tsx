import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export default function SolverPage() {
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [selectedScenario, setSelectedScenario] = useState<number>(1);
  const [selectedAlgorithm, setSelectedAlgorithm] = useState<string>('baseline');
  const [solving, setSolving] = useState(false);
  const [result, setResult] = useState<any>(null);

  useEffect(() => {
    loadScenarios();
  }, []);

  const loadScenarios = async () => {
    try {
      const data = await api.scenarios.getAll();
      setScenarios(data);
      if (data.length > 0) {
        const defaultScenario = data.find((s: any) => s.is_default);
        setSelectedScenario(defaultScenario?.id || data[0].id);
      }
    } catch (error) {
      console.error('Failed to load scenarios:', error);
    }
  };

  const handleSolve = async () => {
    setSolving(true);
    setResult(null);
    try {
      const data = await api.solver.solve(selectedAlgorithm, selectedScenario);
      setResult(data);
      alert('Solution generated successfully!');
    } catch (error: any) {
      alert(`Solver error: ${error.message}`);
    } finally {
      setSolving(false);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Generate Transfer Solution</h2>
      
      <Card>
        <CardHeader>
          <CardTitle>Configuration</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">Parameter Scenario</label>
            <select
              value={selectedScenario}
              onChange={(e) => setSelectedScenario(Number(e.target.value))}
              className="w-full border rounded-md p-2"
            >
              {scenarios.map((scenario) => (
                <option key={scenario.id} value={scenario.id}>
                  {scenario.scenario_name} {scenario.is_default ? '(Default)' : ''}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Algorithm</label>
            <select
              value={selectedAlgorithm}
              onChange={(e) => setSelectedAlgorithm(e.target.value)}
              className="w-full border rounded-md p-2"
            >
              <option value="baseline">Baseline Cost Calculation</option>
              <option value="heuristic">Heuristic Algorithm</option>
              <option value="milp">Mathematical Programming (MILP)</option>
            </select>
          </div>

          <Button onClick={handleSolve} disabled={solving} className="w-full">
            {solving ? 'Solving...' : 'Generate Transfer Solution'}
          </Button>
        </CardContent>
      </Card>

      {result && (
        <Card>
          <CardHeader>
            <CardTitle>Solution Summary</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-sm text-gray-500">Total Cost</p>
                <p className="text-2xl font-bold">${result.total_cost.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Transport Cost</p>
                <p className="text-2xl font-bold">${result.transport_cost.toFixed(2)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Service Level</p>
                <p className="text-2xl font-bold">{(result.service_level * 100).toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Transfers</p>
                <p className="text-2xl font-bold">{result.transfers.length}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
