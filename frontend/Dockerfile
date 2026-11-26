FROM node:22-alpine AS build
WORKDIR /app
COPY frontend/package.json ./frontend/
COPY docs/api/openapi.yaml ./docs/api/openapi.yaml
COPY frontend/ ./frontend/
WORKDIR /app/frontend
RUN npm install && npm run schemas && npm run build
FROM nginx:alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/frontend/dist /usr/share/nginx/html
