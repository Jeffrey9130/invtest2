# Inventory Allocation Assistant (库存调拨助手)

An intelligent multi-warehouse inventory management and allocation optimization system with three calculation engines.

## 🚀 Deployed Application

**The application is now live and accessible at:**
- **Frontend**: https://inventory-transfer-app-kwqe3urc.devinapps.com
- **Backend API**: https://app-vswtcgcx.fly.dev
- **API Documentation**: https://app-vswtcgcx.fly.dev/docs

**Default Login Credentials:**
- **Admin**: `admin@example.com` / `admin123`
- **User**: `user@example.com` / `user123`

> **Note**: The deployed application uses an in-memory database. Data will be reset when the server restarts, which is expected behavior for this deployment.

## Overview

This system provides data-driven inventory allocation recommendations through:
- Baseline cost analysis
- Heuristic optimization algorithms
- Mathematical programming (MILP) using Google OR-Tools

## Features

### User Management
- Email/phone registration
- Two role types: Admin and User
- Admin: Full permissions (data management, scenario configuration, user management)
- User: Read-only access (view data, execute solvers, use saved scenarios)

### Data Management
- 8 core data tables:
  - SKU Master Data
  - Warehouse Master Data
  - Current Inventory
  - Demand Forecast
  - Transport Cost
  - Holding Cost
  - Shortage Cost
  - Warehouse Capacity

- Excel file upload/download (admin only)
- Data validation and error reporting
- Data export functionality
- Template download

### Warehouse Health Monitoring
- Health score calculation based on:
  - Risk SKU ratio (40% weight)
  - Average sufficiency rate (50% weight)
  - Capacity utilization (10% weight)
- Three health levels: Normal (🟢), Warning (🟡), Danger (🔴)
- Real-time SKU-level details

### Parameter Scenarios
- Save and manage different parameter configurations
- Configurable parameters:
  - Target service level
  - Cost coefficients (transport, holding, shortage)
  - Minimum transfer quantity
  - Solver settings
- Default scenario support

### Three Calculation Engines

#### 1. Baseline Cost Calculation
- No inventory transfers
- Calculates costs with current inventory distribution
- Fast execution, used as benchmark

#### 2. Heuristic Algorithm
- Greedy strategy for quick feasible solutions
- Priority-based matching of surplus and deficit
- Considers urgency and transportation costs
- Execution time: < 2 seconds

#### 3. Mathematical Programming (MILP)
- Google OR-Tools solver
- Optimal solution within time limit
- Constraints:
  - Inventory flow balance
  - Service level requirements
  - Warehouse capacity
  - Minimum transfer quantities
- Automatically saves model files (LP and MPS formats)
- Max solver time: 10 seconds (configurable)

### Solution Management
- Complete solution history
- Comparison across different scenarios/algorithms
- Detailed metrics:
  - Total cost breakdown
  - Service level achieved
  - Transfer plan details
  - Warehouse metrics
- Export capabilities (model files, PDF reports)

## Technology Stack

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.12
- **Key Libraries**:
  - pandas: Data manipulation
  - openpyxl: Excel file processing
  - OR-Tools: Mathematical optimization
  - passlib + bcrypt: Password hashing
  - python-jose: JWT authentication

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **UI Components**: shadcn/ui
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Icons**: Lucide React

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Poetry (Python package manager)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install dependencies:
```bash
poetry install
```

3. Start the server:
```bash
cd src
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at http://localhost:8000
API documentation at http://localhost:8000/docs

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The application will be available at http://localhost:5173

### Default Credentials

**Admin Account:**
- Email: admin@example.com
- Password: admin123

**User Account:**
- Email: user@example.com
- Password: user123

## Preset Data

The system comes with preset data for demonstration:

**Warehouses (3):**
- W01: Beijing (Central warehouse)
- W02: Shanghai (Regional warehouse)
- W03: Guangzhou (Regional warehouse)

**SKUs (6):**
- SKU001-SKU006 with varying demand patterns
- Includes scenarios: shortage, overstock, normal

**Complete cost matrices:**
- Transport costs between all warehouse pairs
- Holding costs for all SKU-warehouse combinations
- Shortage costs for all SKU-warehouse combinations

## Architecture

### Data Flow
```
User → Frontend (React) → API (FastAPI) → In-Memory Database
                                       ↓
                        Calculation Engines (Baseline/Heuristic/MILP)
                                       ↓
                            Solution Storage & History
```

### Key Design Decisions

1. **In-Memory Database**: All data stored in memory for fast prototyping. Data is lost on server restart but can be re-uploaded.

2. **Shared Data Model**: All users see the same data. Role-based permissions control modification rights.

3. **Three-Engine Approach**: Provides flexibility between speed (baseline), good solutions (heuristic), and optimal solutions (MILP).

4. **Scenario-Based Configuration**: Parameter scenarios allow comparing different business strategies without changing base data.

## API Endpoints

### Authentication
- POST `/api/auth/register` - User registration
- POST `/api/auth/login` - User login
- GET `/api/auth/me` - Get current user

### Data Management
- GET `/api/data/{table-name}` - Get data table
- POST `/api/data/upload` - Upload Excel file (admin only)
- GET `/api/data/download-template` - Download Excel template
- GET `/api/data/export` - Export all data

### Scenarios
- GET `/api/scenarios/` - List all scenarios
- POST `/api/scenarios/` - Create scenario (admin only)
- PUT `/api/scenarios/{id}` - Update scenario (admin only)
- DELETE `/api/scenarios/{id}` - Delete scenario (admin only)

### Solver
- POST `/api/solver/solve` - Generate transfer solution
- GET `/api/solver/history` - Get solution history
- GET `/api/solver/history/{id}` - Get specific solution
- GET `/api/solver/history/{id}/download-model` - Download model file (MILP only)
- GET `/api/solver/warehouse-health` - Get warehouse health metrics

## Future Enhancements

Potential improvements for production deployment:

1. **Database**: Replace in-memory storage with PostgreSQL or MongoDB
2. **Authentication**: Add OAuth2, multi-factor authentication
3. **Real-time**: WebSocket updates for long-running solvers
4. **Visualization**: Enhanced charts and geographic maps
5. **Reports**: PDF generation for management reports
6. **Multi-tenancy**: Support for multiple organizations
7. **API Rate Limiting**: Protect against abuse
8. **Audit Logging**: Track all data changes
9. **Advanced Analytics**: Machine learning for demand forecasting
10. **Mobile App**: Native mobile applications

## License

MIT

## Author

Built by Devin AI
Contact: Yang Jeffrey (jeffrey.yang9130@gmail.com)
