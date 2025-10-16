#!/bin/bash


echo "Starting Inventory Allocation Assistant..."
echo "=========================================="
echo ""

echo "Starting backend server..."
cd backend/src
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "Backend started (PID: $BACKEND_PID)"
echo "Backend URL: http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo ""

sleep 3

echo "Starting frontend server..."
cd ../../frontend
npm run dev > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend started (PID: $FRONTEND_PID)"
echo "Frontend URL: http://localhost:5173"
echo ""

echo "=========================================="
echo "All services started successfully!"
echo ""
echo "To stop the services, run:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo ""
echo "Logs available at:"
echo "  Backend: /tmp/backend.log"
echo "  Frontend: /tmp/frontend.log"
echo ""
echo "Test credentials:"
echo "  Admin: admin@example.com / admin123"
echo "  User: user@example.com / user123"
