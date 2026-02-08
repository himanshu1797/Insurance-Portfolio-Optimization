#!/bin/bash

# Start the Insurance Portfolio Optimization Tool
echo "Starting Insurance Portfolio Optimization Tool..."
echo "Server will be available at http://localhost:8000"
echo "API documentation at http://localhost:8000/docs"
echo ""
uvicorn main:app --reload --host 0.0.0.0 --port 8000
