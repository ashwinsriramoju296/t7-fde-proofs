#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
python3 server.py &
SRV=$!
sleep 1
echo "health check:"
curl -s http://127.0.0.1:8080/health
echo
wait $SRV
