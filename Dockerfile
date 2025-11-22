# --------------------------
# 1. Base Image
# --------------------------
FROM python:3.10-slim

# Ensure Python outputs in real-time
ENV PYTHONUNBUFFERED=1

# --------------------------
# 2. Working Directory
# --------------------------
WORKDIR /app

# --------------------------
# 3. Copy requirements first
# --------------------------
COPY requirements.txt /app/

RUN pip install --no-cache-dir torch==2.3.1 torchvision==0.18.1 --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir -r requirements.txt

# --------------------------
# 4. Copy project files
# --------------------------
COPY . /app/

# --------------------------
# 5. Expose port
# --------------------------
EXPOSE 8000

# --------------------------
# 6. Run migrations + Gunicorn
# --------------------------
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "4"]
