FROM node:22-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && mkdir /data && chown 65532:65532 /data
COPY backend/ ./backend/
COPY --from=ui /ui/dist ./frontend/dist
WORKDIR /app/backend
ENV MATCH_MODE=lexical TALENTIQ_DB=/data/talentiq.sqlite3
USER 65532:65532
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
