# Pedidos360 Front (Angular) - build y serve con nginx
# Build: docker build -t pedidos360-front -f Dockerfile .
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build -- --configuration local

FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist/pedidos360-front/browser /usr/share/nginx/html
EXPOSE 80
