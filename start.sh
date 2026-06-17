#!/bin/bash
set -e

# Start Streamlit on internal port 8501
streamlit run app.py \
    --server.port=8501 \
    --server.address=0.0.0.0 \
    --server.headless=true \
    --server.maxUploadSize=50 \
    --browser.gatherUsageStats=false &

# Start nginx on port 8080 (proxies to Streamlit + serves /health)
nginx -g 'daemon off;'
