import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

export default function HistoryPage() {
  const [history, setHistory] = useState<any[]>([]);

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const data = await api.solver.getHistory();
      setHistory(data);
    } catch (error) {
      console.error('Failed to load history:', error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Solution History</h2>
      <div className="space-y-4">
        {history.map((solution) => (
          <Card key={solution.id}>
            <CardHeader>
              <CardTitle className="flex justify-between">
                <span>Solution #{solution.id} - {solution.algorithm_type.toUpperCase()}</span>
                <span className="text-sm text-gray-500">
                  {new Date(solution.created_at).toLocaleString()}
                </span>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-5 gap-4 text-sm">
                <div>
                  <p className="text-gray-500">Total Cost</p>
                  <p className="font-bold">${solution.total_cost.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-500">Transport Cost</p>
                  <p className="font-bold">${solution.transport_cost.toFixed(2)}</p>
                </div>
                <div>
                  <p className="text-gray-500">Service Level</p>
                  <p className="font-bold">{(solution.service_level * 100).toFixed(1)}%</p>
                </div>
                <div>
                  <p className="text-gray-500">Transfers</p>
                  <p className="font-bold">{solution.transfers.length}</p>
                </div>
                <div>
                  <p className="text-gray-500">Execution Time</p>
                  <p className="font-bold">{solution.execution_time?.toFixed(2) || 0}s</p>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
        {history.length === 0 && (
          <p className="text-center py-8 text-gray-500">No solution history available</p>
        )}
      </div>
    </div>
  );
}
