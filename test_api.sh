#!/bin/bash

echo "Testing Inventory Allocation Assistant API"
echo "=========================================="
echo ""

# Test 1: Health check
echo "Test 1: Health Check"
curl -s http://localhost:8000/health
echo -e "\n"

# Test 2: Login
echo "Test 2: Admin Login"
TOKEN=$(curl -s -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@example.com","password":"admin123"}' \
  | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
echo "Token obtained: ${TOKEN:0:50}..."
echo ""

# Test 3: Get SKU data
echo "Test 3: Get SKU Master Data"
curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/data/sku-master | head -100
echo -e "\n"

# Test 4: Get warehouse health
echo "Test 4: Get Warehouse Health"
curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/solver/warehouse-health | head -200
echo -e "\n"

# Test 5: Get scenarios
echo "Test 5: Get Parameter Scenarios"
curl -s -H "Authorization: Bearer $TOKEN" \
  http://localhost:8000/api/scenarios/ | head -100
echo -e "\n"

echo "=========================================="
echo "API tests completed!"
