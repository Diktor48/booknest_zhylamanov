FROM node:24-alpine AS frontend
WORKDIR /ui
COPY package*.json .
RUN npm ci --no-audit
COPY src src
COPY public public
COPY styles styles
COPY tsconfig*.json vite.config.ts index.html ./
RUN BACKEND_URL=http://localhost:8000 FRONTEND_URL=http://localhost:5173 npm run build

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN sed -i 's|http://deb|https://deb|g' /etc/apt/sources.list.d/debian.sources && apt-get update && apt-get install -y --no-install-recommends nginx && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app app
COPY backend/migrations migrations
COPY backend/alembic.ini backend/grants9.sql db/seed.sql deploy/initialize.py deploy/serve.py deploy/nginx.conf ./
COPY --from=frontend /ui/dist dist
USER 10001:10001
CMD ["python","serve.py"]
