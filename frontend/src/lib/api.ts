const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData extends LoginCredentials {
  phone?: string;
  role?: 'admin' | 'user';
}

let authToken: string | null = localStorage.getItem('auth_token');

export const setAuthToken = (token: string) => {
  authToken = token;
  localStorage.setItem('auth_token', token);
};

export const clearAuthToken = () => {
  authToken = null;
  localStorage.removeItem('auth_token');
};

const fetchAPI = async (endpoint: string, options: RequestInit = {}) => {
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };

  if (authToken) {
    headers['Authorization'] = `Bearer ${authToken}`;
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
    throw new Error(error.detail || `HTTP ${response.status}`);
  }

  return response.json();
};

export const api = {
  auth: {
    login: async (credentials: LoginCredentials) => {
      const response = await fetchAPI('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify(credentials),
      });
      setAuthToken(response.access_token);
      return response;
    },
    register: async (data: RegisterData) => {
      const response = await fetchAPI('/api/auth/register', {
        method: 'POST',
        body: JSON.stringify(data),
      });
      setAuthToken(response.access_token);
      return response;
    },
    logout: () => {
      clearAuthToken();
    },
  },

  data: {
    getSkuMaster: () => fetchAPI('/api/data/sku-master'),
    getWarehouseMaster: () => fetchAPI('/api/data/warehouse-master'),
    getCurrentInventory: () => fetchAPI('/api/data/current-inventory'),
    getDemandForecast: () => fetchAPI('/api/data/demand-forecast'),
    getTransportCost: () => fetchAPI('/api/data/transport-cost'),
    getHoldingCost: () => fetchAPI('/api/data/holding-cost'),
    getShortageCost: () => fetchAPI('/api/data/shortage-cost'),
    getWarehouseCapacity: () => fetchAPI('/api/data/warehouse-capacity'),
    uploadData: async (file: File) => {
      const formData = new FormData();
      formData.append('file', file);
      const response = await fetch(`${API_URL}/api/data/upload`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
        body: formData,
      });
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
      }
      return response.json();
    },
    downloadTemplate: () => {
      window.open(`${API_URL}/api/data/download-template`, '_blank');
    },
    exportData: () => {
      window.open(`${API_URL}/api/data/export`, '_blank');
    },
  },

  scenarios: {
    getAll: () => fetchAPI('/api/scenarios/'),
    getById: (id: number) => fetchAPI(`/api/scenarios/${id}`),
    create: (data: any) => fetchAPI('/api/scenarios/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
    update: (id: number, data: any) => fetchAPI(`/api/scenarios/${id}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
    delete: (id: number) => fetchAPI(`/api/scenarios/${id}`, {
      method: 'DELETE',
    }),
    setDefault: (id: number) => fetchAPI(`/api/scenarios/${id}/set-default`, {
      method: 'POST',
    }),
  },

  solver: {
    solve: (algorithm: string, scenarioId: number) => 
      fetchAPI(`/api/solver/solve?algorithm=${algorithm}&scenario_id=${scenarioId}`, {
        method: 'POST',
      }),
    getHistory: () => fetchAPI('/api/solver/history'),
    getSolution: (id: number) => fetchAPI(`/api/solver/history/${id}`),
    deleteSolution: (id: number) => fetchAPI(`/api/solver/history/${id}`, {
      method: 'DELETE',
    }),
    downloadModel: (id: number, format: string) => {
      window.open(`${API_URL}/api/solver/history/${id}/download-model?format=${format}`, '_blank');
    },
    compare: (ids: number[]) => fetchAPI(`/api/solver/compare?solution_ids=${ids.join(',')}`),
    getWarehouseHealth: () => fetchAPI('/api/solver/warehouse-health'),
  },
};
