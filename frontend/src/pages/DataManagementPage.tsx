import { useState, useEffect } from 'react';
import { api } from '../lib/api';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';

interface DataManagementPageProps {
  userRole: string;
}

export default function DataManagementPage({ userRole }: DataManagementPageProps) {
  const [activeTab, setActiveTab] = useState('sku-master');
  const [data, setData] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    loadData();
  }, [activeTab]);

  const loadData = async () => {
    try {
      let result;
      switch (activeTab) {
        case 'sku-master':
          result = await api.data.getSkuMaster();
          break;
        case 'warehouse-master':
          result = await api.data.getWarehouseMaster();
          break;
        case 'current-inventory':
          result = await api.data.getCurrentInventory();
          break;
        case 'demand-forecast':
          result = await api.data.getDemandForecast();
          break;
        case 'transport-cost':
          result = await api.data.getTransportCost();
          break;
        default:
          result = [];
      }
      setData(result);
    } catch (error) {
      console.error('Failed to load data:', error);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setUploading(true);
    try {
      await api.data.uploadData(file);
      alert('Data uploaded successfully!');
      loadData();
    } catch (error: any) {
      alert(`Upload failed: ${error.message}`);
    } finally {
      setUploading(false);
    }
  };

  const tabs = [
    { id: 'sku-master', label: 'SKU Master Data' },
    { id: 'warehouse-master', label: 'Warehouse Master Data' },
    { id: 'current-inventory', label: 'Current Inventory' },
    { id: 'demand-forecast', label: 'Demand Forecast' },
    { id: 'transport-cost', label: 'Transport Cost' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">Data Management Center</h2>
        <div className="space-x-2">
          <Button onClick={api.data.downloadTemplate} variant="outline">
            Download Template
          </Button>
          <Button onClick={api.data.exportData} variant="outline">
            Export Data
          </Button>
          {userRole === 'admin' && (
            <Button onClick={() => document.getElementById('file-upload')?.click()} disabled={uploading}>
              {uploading ? 'Uploading...' : 'Upload Data'}
            </Button>
          )}
          <input
            id="file-upload"
            type="file"
            accept=".xlsx"
            className="hidden"
            onChange={handleFileUpload}
          />
        </div>
      </div>

      <div className="border-b border-gray-200">
        <nav className="flex space-x-4">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-2 px-4 text-sm font-medium border-b-2 ${
                activeTab === tab.id
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{tabs.find(t => t.id === activeTab)?.label}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-auto max-h-96">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  {data.length > 0 && Object.keys(data[0]).map((key) => (
                    <th
                      key={key}
                      className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase"
                    >
                      {key.replace(/_/g, ' ')}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {data.map((row, idx) => (
                  <tr key={idx}>
                    {Object.values(row).map((value: any, i) => (
                      <td key={i} className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {typeof value === 'object' ? JSON.stringify(value) : String(value)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            {data.length === 0 && (
              <p className="text-center py-4 text-gray-500">No data available</p>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
