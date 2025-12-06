# Image Python nhẹ
FROM python:3.11-slim

# Biến môi trường cơ bản
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Thư mục làm việc trong container
WORKDIR /app

# Cài các gói hệ thống (nếu dùng PostgreSQL, psycopg2, pillow...)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy file requirements trước để tận dụng cache
COPY requirements.txt /app/

# Cài thư viện Python
RUN pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ source code vào container (trừ những gì bị .dockerignore loại)
COPY . /app/
COPY angelic-center-475116-s9-6a82606560f0.json /app/angelic-center-475116-s9-6a82606560f0.json

# Collect static (nếu có dùng staticfiles)
RUN python manage.py collectstatic --noinput || echo "No static to collect"

# Cloud Run / Docker thường dùng port 8080
ENV PORT=8080
EXPOSE 8080

# Chạy bằng gunicorn, module wsgi là travelcrm.wsgi (vì bạn có folder travelcrm/travelcrm)
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "3", "travelcrm.wsgi:application"]
