FROM python:3.11-slim

WORKDIR /app

# system deps (curl for health/debug, ca-certs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Default: run scripts manually (keeps image generic)
CMD ["bash"]
