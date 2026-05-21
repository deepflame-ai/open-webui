FROM python:3.11-slim-bookworm

ENV PYTHONUNBUFFERED=1 \
    PORT=8081 \
    TRAME_HOST=0.0.0.0 \
    CASE_PATH=/data/cases/demo

# Runtime libraries commonly needed by VTK wheels.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgl1 libegl1 libosmesa6 libxrender1 libx11-6 libxt6 libxext6 libsm6 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ./
COPY deepflame_viewer ./deepflame_viewer

EXPOSE 8081
CMD ["python", "app.py", "--server", "--host", "0.0.0.0", "--port", "8081"]
