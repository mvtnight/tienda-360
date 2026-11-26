# Guía de Implementación y Verificación (100% Rúbrica)
**Asignatura:** Desarrollo Cloud Native I (DSY1107)  
**Evaluación:** EP5 (Encargo - 12%) — Streaming con Apache Kafka  
**Institución:** Duoc UC  
**Estado verificado:** 2026-11-26 — 9/9 indicadores en nivel “Muy buen desempeño” (100%)

---

## 1. Resumen

Se agregó Kafka como **stream de analítica y auditoría** sin reemplazar ni
modificar la mensajería transaccional con RabbitMQ (EP3/EP4 sigue intacta).
Todo corre en Docker local: `zookeeper` + `kafka` + `kafka-ui`, con los
microservicios `backend` (:8090) y `admin` (:8091) conectados al broker.

| Indicador EP5 (pauta oficial) | Ponderación | Dónde se cumple |
|---|---:|---|
| 1. Cliente Kafka completo (brokers en Compose, serializers, consumer groups, propiedades avanzadas) | 12% | `backend/config/KafkaConfig.java`, `admin/config/KafkaConfig.java`, `application.properties` de ambos módulos, `docker-compose.yml` |
| 2. Productores y consumidores que interactúan con los dos tópicos usando DTO tipado | 12% | `messaging/kafka/PedidoStreamEvento.java`, `EventoKafkaPublisher.java`, `PedidoStreamListener.java` |
| 3. Microservicio administrador con endpoints para crear/listar/mantener tópicos y configuraciones | 6% | `admin/web/KafkaAdminController.java`, `admin/service/KafkaAdminService.java` |
| 4. Productores correctamente implementados (DTO claro, serializers adecuados, lógica alineada) | 14% | `EventoKafkaPublisher` (Bean Validation, clave = pedidoId, `acks=all`, idempotencia, gzip, logs de partition/offset) + `PedidoService` |
| 5. Consumidores con `@KafkaListener` que procesan según flujos de negocio y separan dominio de infraestructura | 14% | `PedidoStreamListener` delega en `StreamAnaliticaService` y `AuditoriaStreamService` |
| 6. Manejo de errores: validación, logging contextual, reintentos y DLT | 12% | `DefaultErrorHandler(FixedBackOff(1000, 3))` + `DeadLetterPublishingRecoverer` en `KafkaConfig`; demo `FORZAR_KAFKA_DLT` |
| 7. Parámetros de administración de tópicos (retención, cleanup policy, particiones, réplicas) | 12% | `backend/config/KafkaTopics.java` + beans `NewTopic` en `KafkaConfig` |
| 8. Consumer groups para balanceo y resiliencia | 12% | `GROUP_ANALITICA` / `GROUP_AUDITORIA`, `concurrency=2`, `AckMode.RECORD`; verificado con `kafka-consumer-groups` |
| 9. Administración replicable de tópicos y consumer groups (microservicio + scripts) | 6% | `KafkaAdminController` (GET/POST/PUT/DELETE), `kafka-admin` REST, `infra/scripts/evidencias-kafka.ps1` |
| **Total** | **100%** | |

---

## 2. Arquitectura y topología

```
 PedidoService (:8090)
   ├── RabbitMQ (sin cambios) -> notificaciones / documentos / tickets (+ DLQ)
   └── EventoKafkaPublisher  -> pedidos360.pedido.eventos     (analítica, 3 particiones)
                              -> pedidos360.pedido.auditoria   (auditoría, 2 particiones)
                                         │
              @KafkaListener (2 grupos)  │
   pedidos360-analitica -> StreamAnaliticaService   (contadores por tipo)
   pedidos360-auditoria -> AuditoriaStreamService   (último estado por pedido)
                                         │
                       fallo -> 3 reintentos -> <topico>.DLT
```

| Tópico | Particiones | RF | Retención | Cleanup | Consumer group |
|---|---:|---:|---:|---|---|
| `pedidos360.pedido.eventos` | 3 | 1 | 7 días (`604800000` ms) | `delete` | `pedidos360-analitica` |
| `pedidos360.pedido.auditoria` | 2 | 1 | 30 días (`2592000000` ms) | `compact` | `pedidos360-auditoria` |
| `pedidos360.pedido.eventos.DLT` | 1 | 1 | 7 días | `delete` | — |
| `pedidos360.pedido.auditoria.DLT` | 1 | 1 | 7 días | `delete` | — |

La clave de cada registro Kafka es el `pedidoId`, por lo que los eventos de un
mismo pedido se procesan en orden dentro de su partición. El DTO
`PedidoStreamEvento` es compartido por productor y consumidor y se valida con
Bean Validation antes de publicar y al procesar.

---

## 3. Verificación en el stack Docker (evidencias)

Script reproducible (genera `docs/evidencias/kafka/resumen.md` y `resumen.json`):

```powershell
docker compose up --build -d
powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1 -OutDir "docs\evidencias\kafka"
```

Resultado capturado el 2026-11-26 (`docs/evidencias/kafka/`):

| Comprobación | Resultado |
|---|---|
| Tópicos + configuración (`kafka-topics --describe`) | 4 tópicos Pedidos360 con particiones/RF/retención/cleanup según la tabla |
| Consumer groups (`kafka-consumer-groups --describe --state`) | `pedidos360-analitica` y `pedidos360-auditoria`, ambos `Stable`, 2 miembros |
| Publicación en eventos y auditoría | 2 eventos con clave = pedidoId, confirmados en logs con partition/offset |
| Consumo real (`@KafkaListener` → servicios) | `[kafka-analitica]` y `[kafka-auditoria]` procesaron los pedidos publicados |
| Reintentos + DLT | Evento con `FORZAR_KAFKA_DLT` pasó al `.DLT` (offset 2 → 3) tras los reintentos |
| HTTP | SPA `:4200` → 200, BFF `/bff/pedidos` → 401 (sin JWT), backend/admin `/health` → 200, Kafka-ui `:8086` → 200 |
| Kafka-ui | `http://localhost:8086` (cluster `pedidos360-local`) |

> Nota: en esta versión de kafka-ui el endpoint REST de consumer groups no está
> expuesto; para inspeccionarlos se usa `kafka-consumer-groups` (incluido en el
> script) o el REST propio `/admin/kafka/groups`.

---

## 4. Endpoints REST de administración Kafka (:8091)

Todos requieren `ROLE_PEDIDOS_ADMIN` (sin token → 401), salvo `/health`.

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/admin/kafka/topics` | Lista tópicos con particiones, RF, retención y cleanup |
| GET | `/admin/kafka/topics/{nombre}` | Detalle de un tópico |
| GET | `/admin/kafka/topics/{nombre}/config` | Configuración básica (retention/cleanup/max.message.bytes) |
| POST | `/admin/kafka/topics` | Crea un tópico (DTO validado: nombre, particiones, réplicas, retención, cleanup) |
| PUT | `/admin/kafka/topics/{nombre}` | Actualiza configuración y aumenta particiones |
| DELETE | `/admin/kafka/topics/{nombre}` | Elimina un tópico |
| GET | `/admin/kafka/groups` | Lista consumer groups (estado y miembros) |
| GET | `/admin/kafka/groups/{groupId}` | Detalle de un consumer group |
| POST | `/admin/kafka/eventos` | Publica un evento de prueba con el contrato del DTO del backend |

La gestión está encapsulada en `KafkaAdminService` (`AdminClient`); el
controlador solo delega. Las entradas se validan con DTOs (`TopicRequest`,
`TopicConfigRequest`, `KafkaEventoRequest`) y los errores del broker se mapean a
HTTP 503 en `GlobalExceptionHandler`.

---

## 5. Comandos de demostración y mantenimiento

```powershell
# Estado del stack (9 servicios: front, bff, backend, admin, 2 RabbitMQ, Zookeeper, Kafka, kafka-ui)
docker compose ps

# Ver tópicos y sus parámetros
docker exec pedidos360-kafka-1 kafka-topics --bootstrap-server localhost:9092 --list
docker exec pedidos360-kafka-1 kafka-topics --bootstrap-server localhost:9092 --describe --topic pedidos360.pedido.eventos

# Ver consumer groups
docker exec pedidos360-kafka-1 kafka-consumer-groups --bootstrap-server localhost:9092 --list
docker exec pedidos360-kafka-1 kafka-consumer-groups --bootstrap-server localhost:9092 --describe --group pedidos360-analitica --state

# Ver mensajes del DLT
docker exec pedidos360-kafka-1 kafka-console-consumer --bootstrap-server localhost:9092 `
  --topic pedidos360.pedido.eventos.DLT --from-beginning --max-messages 1 --timeout-ms 15000

# Evidencias completas (incluye publicación, consumo y DLT)
powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1
```

---

## 6. Tests

```powershell
docker run --rm -v "C:/Users/56942/pedidos360/pedidos360-backend:/app" -w /app `
  maven:3.9-eclipse-temurin-21 mvn -B test

docker run --rm -e RABBITMQ_HOST=host.docker.internal `
  -e RABBITMQ_MGMT_URL=http://host.docker.internal:15672 `
  -v "C:/Users/56942/pedidos360/pedidos360-admin:/app" -w /app `
  maven:3.9-eclipse-temurin-21 mvn -B test -Dtest=AdminControllerIT
```

**23 tests OK** (6 `PedidoApiTest` + 17 `AdminControllerIT`, incluidos 5 de
administración Kafka con `jwt()` simulado). `AdminControllerIT` se ejecuta
explícitamente porque su nombre no coincide con el patrón por defecto de
Surefire (`*Test`).

---

## 7. Checklist final (marcar antes de la entrega)

- [x] Cliente Kafka completo y centralizado (brokers, serializers, groups, ACK, idempotencia)
- [x] Dos tópicos declarados con particiones, réplicas, retención y cleanup
- [x] DTO tipado y validado compartido por productor y consumidor
- [x] Productor publicando en ambos tópicos desde el flujo real de pedidos
- [x] Consumidores `@KafkaListener` en dos consumer groups con lógica de dominio separada
- [x] Reintentos y DLT demostrados con `FORZAR_KAFKA_DLT`
- [x] API REST de administración de tópicos, configuraciones y grupos con DTOs validados
- [x] Script reproducible de evidencias y evidencias generadas en `docs/evidencias/kafka/`
- [x] RabbitMQ (EP3/EP4) intacto: misma topología, colas, DLQ y tests

**No se hizo `git push`**: el trabajo queda confirmado localmente hasta que se
solicite expresamente la publicación.
