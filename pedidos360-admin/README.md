# pedidos360-admin

Microservicio administrador de mensajería (Spring Boot 3, Java 21). Requiere rol `PEDIDOS_ADMIN`.

- Puerto: **8091**
- Health: `http://localhost:8091/health`
- Swagger UI: `http://localhost:8091/swagger-ui.html` (botón **Authorize** para pegar el access_token)
- OpenAPI JSON: `http://localhost:8091/v3/api-docs`

## Endpoints RabbitMQ

| Método | Ruta | Uso |
|---|---|---|
| GET | `/admin/queues` | Lista colas y profundidad |
| GET | `/admin/dlq` | Lista las 3 colas DLQ con su profundidad |
| GET | `/admin/queues/{nombre}/messages` | Inspecciona mensajes |
| DELETE | `/admin/queues/{nombre}/messages` | Purga una cola |
| POST | `/admin/eventos` | Publica un evento (`forzarDlq` opcional) |
| POST/DELETE | `/admin/queues`, `/admin/exchanges`, `/admin/bindings` | Administra topología (`AmqpAdmin`) |

## Endpoints Kafka

| Método | Ruta | Uso |
|---|---|---|
| GET | `/admin/kafka/topics` | Lista tópicos |
| GET | `/admin/kafka/topics/{nombre}` | Detalle y particiones |
| GET | `/admin/kafka/topics/{nombre}/config` | Configuración |
| POST/PUT/DELETE | `/admin/kafka/topics` | Crea/modifica/elimina tópicos (`AdminClient`) |
| GET | `/admin/kafka/groups` | Consumer groups |
| GET | `/admin/kafka/groups/{id}` | Detalle del grupo |
| POST | `/admin/kafka/eventos` | Publica un evento de prueba |

## Ejecutar

```bash
# con Maven (el repo incluye wrapper si está disponible)
mvn spring-boot:run

# o con Docker
docker build -t pedidos360-admin . && docker run --rm -p 8091:8091 pedidos360-admin
```

Variables: `RABBITMQ_*`, `RABBITMQ_MGMT_URL`, `KAFKA_BOOTSTRAP_SERVERS`, `CORS_ALLOWED_ORIGINS`, `AZURE_*`.
