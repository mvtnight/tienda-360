# pedidos360-backend

Microservicio Spring Boot 3 (Java 21) que expone la API REST de pedidos y publica/consume eventos en **RabbitMQ** y **Kafka**.

- Puerto: **8090**
- Swagger UI: `http://localhost:8090/swagger-ui.html`
- OpenAPI JSON: `http://localhost:8090/v3/api-docs`
- Health: `http://localhost:8090/health` (público)

## Responsabilidades

- CRUD de pedidos con RBAC (`PEDIDOS_ADMIN`, `PEDIDOS_VENDEDOR`) validando el JWT contra JWKS, issuer y audience.
- Mensajería transaccional en RabbitMQ: `notificaciones.pedidos`, `documentos.pedidos`, `tickets.pedidos`, cada una con su DLQ (`*.dlq`), ACK manual y 3 reintentos.
- Streaming analítico en Kafka: `pedidos360.pedido.eventos` (delete, 7 días) y `pedidos360.pedido.auditoria` (compact, 30 días), con grupos `pedidos360-analitica` y `pedidos360-auditoria`, reintentos y DLT.

## Ejecutar

```bash
# local (requiere RabbitMQ y Kafka en localhost)
./mvnw spring-boot:run

# compilar y empaquetar
./mvnw -DskipTests package
```

En Windows: `.\mvnw.cmd`.

## Variables de entorno

| Variable | Default local |
|---|---|
| `RABBITMQ_HOST` / `RABBITMQ_PORT` | `localhost` / `5672` |
| `RABBITMQ_USER` / `RABBITMQ_PASS` | `admin` / `admin` |
| `KAFKA_BOOTSTRAP_SERVERS` | `localhost:9092` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:4200` |
| `AZURE_TENANT_ID` | tenant del curso |
| `AZURE_EXPOSED_APP_CLIENT_ID` | client ID de la API |

Base de datos: H2 en memoria (`jdbc:h2:mem:pedidos360`).

## Pruebas

```bash
./mvnw test
```
