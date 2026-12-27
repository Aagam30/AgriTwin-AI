FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1
WORKDIR /app
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 && rm -rf /var/lib/apt/lists/*
COPY backend/ backend/
COPY scripts/yield_features.py scripts/
COPY web/dashboard/ web/dashboard/
COPY data/features/yield_features.csv data/features/
COPY data/processed/points.csv data/processed/
COPY reports/metrics/weather_stats.csv reports/metrics/
COPY reports/predictions/mandi_forecasts_selected.csv reports/predictions/
COPY models/risk/*_Logistic.joblib models/risk/
COPY models/yield/Soyabean_90_History.joblib models/yield/Wheat_90_Ridge.joblib models/yield/
ENV AGRITWIN_DB=/var/lib/agritwin/farmers.sqlite3
RUN mkdir -p /var/lib/agritwin && chown 10001:10001 /var/lib/agritwin
USER 10001:10001
EXPOSE 8000
HEALTHCHECK --interval=20s --timeout=5s --start-period=30s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=4)"
CMD ["python","-m","uvicorn","backend.main:app","--host","0.0.0.0","--port","8000", "--no-access-log"]
