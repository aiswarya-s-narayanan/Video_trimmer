FROM python:3.10-slim

WORKDIR /app

# Install system dependencies required by OpenCV (libgl1, etc.)
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

# 1. Install all standard requirements (including numpy, opencv, and ultralytics) first.
# This ensures numpy is properly installed before special wheels are introduced.
RUN pip install --no-cache-dir -r requirements.txt

# 2. Install CPU-only PyTorch and TorchVision (must be after numpy is established)
# RUN pip install --no-cache-dir torch==2.2.2+cpu torchvision==0.17.2+cpu \
#     -f https://download.pytorch.org/whl/cpu/torch_stable.html

# 3. Avoid CUDA downloads inside Ultralytics
ENV ULTRALYTICS_FORCE_CPU=True

COPY . .

EXPOSE 8000

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]