#!/bin/bash
echo "Starting PELS server..."
python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
