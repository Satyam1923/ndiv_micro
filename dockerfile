# ---------------------------
# Step 1: Base image
# ---------------------------
FROM python:3.12-slim

# ---------------------------
# Step 2: Install system dependencies required for OpenCV
# ---------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    libsm6 \
    libxext6 \
    libgl1 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ---------------------------
# Step 3: Set work directory
# ---------------------------
WORKDIR /app

# ---------------------------
# Step 4: Install Python dependencies
# ---------------------------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ---------------------------
# Step 5: Copy project files
# ---------------------------
COPY . .

# ---------------------------
# Step 6: Expose API port
# ---------------------------
EXPOSE 8000

# ---------------------------
# Step 7: Start FastAPI server
# ---------------------------
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
