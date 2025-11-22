FROM python:3.10-slim
ENV PYTHONUNBUFFERED=1 \
	PYTHONDONTWRITEBYTECODE=1 \
	PIP_DISABLE_PIP_VERSION_CHECK=1 \
	PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir torch==2.3.1 torchvision==0.18.1 --index-url https://download.pytorch.org/whl/cpu \
	&& pip install --no-cache-dir -r requirements.txt \
	&& rm -rf /root/.cache
COPY . ./
EXPOSE 8007
RUN adduser --disabled-password --gecos "" appuser \
	&& chown -R appuser /app
USER appuser
RUN python manage.py collectstatic --noinput
CMD ["/bin/sh", "-c", "python manage.py migrate --noinput && gunicorn config.wsgi:application --bind 0.0.0.0:8007 --workers 1 --timeout 240"]
