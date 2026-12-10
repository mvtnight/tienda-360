# Pedidos360 — Cloud Native (IDaaS + RabbitMQ + Kafka)

> **Evaluación Final Transversal · DSY1107**
> Repositorios de entrega:
> - Frontend Angular: https://github.com/mvtnight/pedidos360-frontend
> - Backend + BFF + admin: https://github.com/mvtnight/pedidos360-backend
>
> Este monorepo queda como **integración y evidencia** (compose completo, docs y capturas).

## Quickstart

| Servicio | Puerto | URL |
|---|---:|---|
| SPA Angular | 4200 | http://localhost:4200 |
| BFF | 8085 | http://localhost:8085/health |
| Backend | 8090 | http://localhost:8090/swagger-ui.html |
| Admin (Rabbit/Kafka) | 8091 | http://localhost:8091/swagger-ui.html |
| RabbitMQ UI (nodo 1) | 15672 | http://localhost:15672 |
| RabbitMQ UI (nodo 2) | 15673 | http://localhost:15673 |
| Kafka-ui (stack base) | 8086 | http://localhost:8086 |
| Kafka-ui (EP6 3+3) | 8087 | http://localhost:8087 |

```powershell
# Stack base (RabbitMQ 2 nodos + Kafka + backend + BFF + admin + SPA)
Copy-Item .env.example .env      # opcional: personalizar variables
docker compose up -d --build
docker compose ps

# Clúster Kafka 3 Zookeeper + 3 brokers + Kafka-ui (EP6)
# Requiere detener el stack base en equipos con 3,5 GiB de RAM.
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d

# Si el 8087 se siente lento o los tópicos no muestran ISR 1,2,3,
# recrea el clúster con volúmenes limpios (no hay datos que conservar):
# docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml down -v
# docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d
```

Usuarios de prueba: `jose@matiaspulgar.onmicrosoft.com` (`PEDIDOS_ADMIN`) y
`maria@matiaspulgar.onmicrosoft.com` (`PEDIDOS_VENDEDOR`). Contraseña entregada en AVA.

Guion recomendado (demo visual, casi sin terminal): `docs/eft/guion-video-simple.md`.
Guion detallado anterior (referencia): `docs/eft/guion-video.md`.

Sistema de pedidos construido por etapas sobre Azure AD y ejecutado hoy **100 % en Docker local**:

- **Etapa 1:** autenticación/autorización de punta a punta con **Azure AD (Entra ID)**
  y un **API Manager en AWS** que valida el mismo token con los mismos criterios que el BFF
  (recursos AWS dados de baja; ver más abajo).
- **Etapa 3 (EP3/EP4):** **mensajería asíncrona con RabbitMQ** (clúster de 2 nodos,
  3 colas + DLQ, exchanges direct/topic, ACK manual) y un **microservicio administrador**
  que crea/elimina colas, exchanges y bindings vía `AmqpAdmin`.
- **Etapa 5 (EP5):** **streaming con Apache Kafka** (2 tópicos + DLT, productores y
  consumidores tipados, `@KafkaListener`, reintentos/DLT, consumer groups y administración
  REST). Kafka complementa a RabbitMQ: no reemplaza la mensajería transaccional.

```
┌────────────┐  (1) login (Authorization Code + PKCE)  ┌────────────────────┐
│ SPA Angular│ ───────────────────────────────────────▶│   Azure AD Tenant  │
│ + MSAL v5  │ ◀───────────────────────────────────────│ (JWKS / tokens)    │
└─────┬──────┘                                         └────────────────────┘
      │ (2) access_token (Bearer) → api://6da3f8f4-…/access_as_user
      ▼
┌──────────────────┐  (3) valida token: firma JWKS, iss, aud, exp/nbf
│ BFF (Spring Boot)│ ── reenvía el MISMO Bearer ────────────────┐
│  :8085           │    token inválido = 401                    ▼
└──────────────────┘                                ┌──────────────────────────┐
                                                   │ API Manager (API Gateway)│
                                                   │ JWT authorizer: mismas   │
      (4) via PEDIDOS_API_URL ────────────────▶    │ validaciones (iss/aud/exp)│
                                                   └────────────┬─────────────┘
                                                                ▼
                                                   ┌──────────────────────────┐
                                                   │ Backend Spring Boot :8090│
         ALB + EC2 (Auto Scaling)                  │ roles PEDIDOS_* (RBAC     │
                                                   │ 200 / 401 / 403)          │
                                                   └──────────────────────────┘
```

## Módulos

| Ruta | Puerto | Rol |
|---|---|---|
| `pedidos360-front/` | 4200 | SPA Angular + MSAL v5. Login/logout, guards, interceptor (Bearer), claims/roles en Dashboard, botón "Copiar access_token". |
| `pedidos360-bff/` | 8085 | BFF. Valida el JWT (JWKS + iss + aud + exp/nbf) y reenvía el mismo Bearer al API Manager. |
| `pedidos360-backend/` | 8090 | Resource server. CRUD de pedidos con RBAC (PEDIDOS_ADMIN / PEDIDOS_VENDEDOR). Productor y consumidores RabbitMQ (`@RabbitListener`, ACK manual, DLQ) y productor/consumidores Kafka (`@KafkaListener`, DTO tipado, DLT). `/health` público. |
| `pedidos360-admin/` | 8091 | Microservicio administrador de mensajería. REST para RabbitMQ (colas, exchanges, bindings vía `AmqpAdmin`) y Kafka (tópicos, configuraciones, consumer groups y publicación de eventos vía `AdminClient`). Requiere rol `PEDIDOS_ADMIN`. |
| `docker-compose.yml` | - | **Stack local completo en Docker**: RabbitMQ (2 nodos) + Zookeeper + Kafka + kafka-ui + backend + BFF + admin + SPA (nginx). Un solo `docker compose up`. |
| `infra/` | - | CloudFormation (dado de baja), `deploy.ps1`, `rabbitmq-cluster.ps1`, `evidencias-mensajeria.ps1`, `evidencias-kafka.ps1`, user-data. |
| `docs/` | - | Evidencias y guías: `rubrica-ep3-ep4-dsy1107.md`, `rubrica-ep5-dsy1107.md`, `rubrica-ep6-presentacion-dsy1107.md`, `pauta-evaluacion-ep6-presentacion.md`, `pauta-evaluacion-ep6-presentacion.pdf`, `guion-EP4-pedidos360.md`, `presentacion-EP2.md`, `api-manager-aws-consola.md`, `GUIA-DEFENSA.txt`. |

## Mensajería con RabbitMQ (Etapa 3)

```
 Backend :8090 (PedidoService)                      RabbitMQ (clúster 2 nodos)
 ┌──────────────────┐   pedido.notificacion (Direct)  ┌───────────────────────────┐
 │ EventoPublisher  │ ───────────────────────────────▶│ exchange: pedido.notificacion
 └──────────────────┘                                 │           pedido.documento (topic)
                                                      │           ticket (topic)          │
 ┌──────────────────┐  @RabbitListener (ACK manual)   │ + DLX .dlx por dominio            │
 │ Notificacion     │◀── notificaciones.pedidos ──────│                                   │
 │ Documento        │◀── documentos.pedidos ──────────│  3 colas + 3 DLQ                  │
 │ Ticket           │◀── tickets.pedidos ─────────────└───────────────────────────────────┘
 └──────────────────┘   fallo → 3 reintentos → NACK → *.dlq
```

- **Colas (3)**: `notificaciones.pedidos`, `documentos.pedidos`, `tickets.pedidos`,
  cada una con su DLQ (`*.dlq`) y su exchange (Direct `pedido.notificacion`;
  Topic `pedido.documento` con `pedido.documento.*`; Topic `ticket` con `ticket.*`).
- **Cadena de eventos**: *crear pedido* → notificación → documento generado → ticket
  (si el total ≥ 1000); *cancelar* → notificación + ticket de cancelación;
  *cambiar estado* → evento de estado.
- **Robustez**: `EventoPublisher` es fail-safe (no rompe el flujo HTTP si RabbitMQ cae);
  consumidores con `acknowledge-mode=manual`, `prefetch=1`; 3 reintentos y luego
  `basicNack(requeue=false)` → DLQ (marcar `FORZAR_DLQ` en el detalle fuerza el fallo).
- **Nombres centralizados** en `RabbitConfig` (clase de constantes única).

## Streaming con Kafka (Etapa 5 / EP5)

Kafka se agrega como **flujo de analítica y auditoría** del mismo evento de
negocio; RabbitMQ sigue resolviendo la mensajería transaccional (EP3/EP4 no se
modificó). Al crear/cambiar estado/cancelar un pedido, `PedidoService` publica
en ambos tópicos sin alterar la cadena RabbitMQ.

```
  PedidoService :8090
     ├── EventoPublisher  ──▶ RabbitMQ (notificaciones / documentos / tickets + DLQ)
     └── EventoKafkaPublisher ─▶ pedidos360.pedido.eventos   (3 particiones, 7 días, delete)
                              └─▶ pedidos360.pedido.auditoria (2 particiones, 30 días, compact)
                                        │
        @KafkaListener (grupos distintos) │
     pedidos360-analitica  ─▶ StreamAnaliticaService  (contadores por tipo)
     pedidos360-auditoria  ─▶ AuditoriaStreamService  (último estado por pedido)
                                        └─ fallo → 3 reintentos → <tópico>.DLT
```

| Tópico | Particiones | RF | Retención | Cleanup | Consumer group |
|---|---:|---:|---:|---|---|
| `pedidos360.pedido.eventos` | 3 | 1 | 7 días | `delete` | `pedidos360-analitica` |
| `pedidos360.pedido.auditoria` | 2 | 1 | 30 días | `compact` | `pedidos360-auditoria` |
| `*.DLT` (uno por tópico) | 1 | 1 | 7 días | `delete` | — |

- **DTO tipado:** `PedidoStreamEvento` (Bean Validation) es usado por productor
  y consumidor; la clave Kafka es el `pedidoId` para conservar el orden por pedido.
- **Cliente completo:** `KafkaConfig` define `ProducerFactory` (`acks=all`,
  idempotencia, gzip, 3 reintentos), `ConsumerFactory` JSON sin type headers,
  `KafkaAdmin` con `NewTopic` (particiones/réplicas/retención/cleanup),
  `concurrency=2` y ACK por registro.
- **Errores:** `DefaultErrorHandler` con `FixedBackOff(1000, 3)` y
  `DeadLetterPublishingRecoverer` → `<topico>.DLT`. Demo: incluir
  `FORZAR_KAFKA_DLT` en el campo `detalle` de un evento.
- **Admin REST** (`/admin/kafka/**`, rol `PEDIDOS_ADMIN`): `GET/POST/PUT/DELETE
  /admin/kafka/topics`, `GET /admin/kafka/topics/{nombre}/config`,
  `GET /admin/kafka/groups`, `GET /admin/kafka/groups/{id}` y
  `POST /admin/kafka/eventos`; implementado con `AdminClient` en `KafkaAdminService`.
- **UI:** kafka-ui en http://localhost:8086 (cluster `pedidos360-local`).
- **Detalle completo y evidencias:** `docs/rubrica-ep5-dsy1107.md` y
  `docs/evidencias/kafka/resumen.md` / `resumen.json`.

## Despliegue en AWS (DADO DE BAJA)

> ⚠️ **Dado de baja el 2026-10-15**: se eliminaron los stacks CloudFormation
> `pedidos360-rabbitmq`, `pedidos360-alb` y `pedidos360-httpapi`, el bucket S3
> `pedidos360-matiaspulgar` y la distribución CloudFront. El proyecto ahora corre
> **100 % en Docker local**. Lo siguiente es referencia histórica / para re-desplegar.

- **Api Manager (endpoint)**: `https://pyb1wkfvcg.execute-api.us-east-2.amazonaws.com` (stage `$default`)
- **Stack ALB + EC2**: `pedidos360-alb` (ALB `pedidos360-alb-dev-2080390497.us-east-2.elb.amazonaws.com`, EC2 `i-068c9d685225f19f3`)
- **Stack API Manager**: `pedidos360-httpapi`
- Región `us-east-2`, cuenta `637423629193`; bucket `pedidos360-matiaspulgar` (jar: `pedidos360-backend.jar`).
- El API Manager valida JWT en **todas** las rutas (GET/POST/PATCH/DELETE `/api/pedidos…` y `/health`), con CORS para `http://localhost:4200`.

## Web pública (CloudFront + S3) — DADO DE BAJA

> ⚠️ Eliminados el 2026-10-15 (distribución `E2G724OS67RE8F`, OAI `E2Z0KEJW8C69D6`
> y bucket `pedidos360-matiaspulgar`). En su lugar se sirve la SPA con el contenedor
> **nginx** de Docker en `http://localhost:4200`.

La SPA también está publicada en internet (build `ng build` con `environment.prod.ts`):

- **URL:** https://d2u1dalj9nm2b1.cloudfront.net (CloudFront `E2G724OS67RE8F`)
- Origen: `s3://pedidos360-matiaspulgar/web/` (vía OAI `E2Z0KEJW8C69D6`, bucket privado)
- El build público llama **directo al API Manager** (`/api/pedidos`) con el token PKCE;
  el interceptor de MSAL adjunta el Bearer al origen `…execute-api…`. Deep links
  (`/dashboard`) sirven `index.html` (error 403/404 → 200).
- **Login:** la app registration SPA en Azure debe tener la Redirect URI
  `https://d2u1dalj9nm2b1.cloudfront.net` (Authentication → Single-page application).
- CORS: API Gateway y backend EC2 aceptan `http://localhost:4200` **y** la URL pública.
- Para re-publicar: `cd pedidos360-front && npm.cmd run build`, luego
  `aws s3 sync dist\pedidos360-front\browser s3://pedidos360-matiaspulgar/web/ --delete` y
  `aws cloudfront create-invalidation --distribution-id E2G724OS67RE8F --paths "/*"`.

Volver a desplegar desde cero (S3 → ALB/EC2 → API Gateway):

```powershell
powershell -ExecutionPolicy Bypass -File infra\scripts\deploy.ps1
```

## Datos de configuración

| Dato | Valor |
|---|---|
| Tenant (Directory) ID | `0b4bca41-b3f5-427c-aeac-2dbcd055f91d` |
| Dominio | `matiaspulgar.onmicrosoft.com` |
| Client ID App SPA | `54b906c8-47fb-4066-a49a-b3aa7f05427e` |
| Client ID App API (pedidos-api) | `6da3f8f4-905c-4c76-abf0-c711d0dd3926` |
| Scope | `api://6da3f8f4-905c-4c76-abf0-c711d0dd3926/access_as_user` |
| Issuer de TODOS los tokens | `https://sts.windows.net/<tenant>/` (tokens v1.0: la app API no fija `accessTokenAcceptedVersion`; PKCE y ROPC emiten este issuer) |
| Usuarios de prueba | `maria@…` (PEDIDOS_VENDEDOR) y `jose@…` (PEDIDOS_ADMIN) |

> Los roles vienen en el claim `roles` en minúsculas; las aplicaciones los
> normalizan a `PEDIDOS_ADMIN`/`PEDIDOS_VENDEDOR` para el RBAC.

## Levantar todo en Docker (local) — recomendado

Un solo comando deja el stack completo corriendo: **RabbitMQ (2 nodos) + Zookeeper + Kafka + kafka-ui + backend + BFF + admin + SPA**.

```powershell
# desde la raíz del repo
docker compose up --build -d     # build + arranque en segundo plano
docker compose ps                # estado de los contenedores
docker compose logs -f backend   # logs de un servicio
docker compose down              # apagar (RabbitMQ y Kafka persisten en volúmenes)
docker compose down -v           # apagar y borrar volúmenes (reinicia RabbitMQ y Kafka)
```

| Servicio | URL local (host) |
|---|---|
| SPA (Angular) | http://localhost:4200 |
| BFF | http://localhost:8085 |
| Backend | http://localhost:8090/health |
| Admin | http://localhost:8091/health |
| RabbitMQ UI (node1) | http://localhost:15672 (admin/admin) |
| RabbitMQ UI (node2) | http://localhost:15673 (admin/admin) |
| Zookeeper | `localhost:2181` |
| Kafka broker (host) | `localhost:9092` (interno: `kafka:29092`) |
| kafka-ui | http://localhost:8086 |

- **Imágenes Java**: `pedidos360-backend/Dockerfile`, `pedidos360-bff/Dockerfile` y
  `pedidos360-admin/Dockerfile` (multi-stage `maven:3.9-eclipse-temurin-21` → `eclipse-temurin:21-jre`).
- **Front**: `pedidos360-front/Dockerfile` compila con `node:22-alpine`
  (config Angular **`local`**, que **no** aplica el `fileReplacement` a
  `environment.prod.ts`, por lo que usa `bffUrl: http://localhost:8085` y
  `apiGateway.enabled=false`) y se sirve con `nginx:alpine` (`nginx.conf`, fallback SPA).
- Networking interno: el backend y el admin apuntan a `rabbitmq-node1:5672`/`:15672`
  y a `kafka:29092`; el BFF al backend `http://backend:8090`. El **navegador** (host)
  llama al BFF en `http://localhost:8085` y a kafka-ui en `http://localhost:8086`
  (CORS y Redirect URI de Azure ya usan `http://localhost:4200`).
- ⚠️ No ejecutar a la vez el compose de la raíz y `infra/rabbitmq/docker-compose.yml`
  (usan los mismos puertos 5672/15672/5673/15673).

### Si Docker Desktop se reinicia y algo no responde

Los contenedores se levantan solos (`restart: unless-stopped`), pero el proxy de
puertos de Docker Desktop puede quedar desactualizado para los contenedores
antiguos, y `rabbitmq-node2` puede quedar en `Exited`. Comprobación y arreglo:

```powershell
docker compose ps                                  # node2 debe estar Up; si no:
docker compose up -d rabbitmq-node2                # reincorporarlo al clúster
curl.exe http://localhost:4200/                    # 200
curl.exe http://localhost:8090/health              # 200
curl.exe http://localhost:8091/health              # 200
curl.exe http://localhost:8085/bff/pedidos         # 401 (sin JWT, esperado)
curl.exe http://localhost:8086/                    # 200 (kafka-ui)
```

Si alguno de los servicios Java o el front da `000` / conexión reiniciada,
recrearlos para regenerar el mapeo de puertos:

```powershell
docker compose up -d --force-recreate backend bff admin front
```

## Puesta en marcha (local, sin Docker)

```bash
# 0) RabbitMQ → clúster local de 2 nodos (5672/5673; UI 15672/15673, admin/admin)
powershell -ExecutionPolicy Bypass -File infra\scripts\rabbitmq-cluster.ps1 up
# 0b) Kafka → docker compose up -d zookeeper kafka kafka-ui (broker :9092, UI :8086)
# 1) backend  → :8090
cd pedidos360-backend && mvnw.cmd package && java -jar target\pedidos360-backend.jar
# 2) bff      → :8085  (opcional: apuntar al API Manager de AWS)
cd pedidos360-bff && mvnw.cmd package && java -jar target\pedidos360-bff-0.0.1-SNAPSHOT.jar
#    con el API Manager de AWS:
set PEDIDOS_API_URL=https://pyb1wkfvcg.execute-api.us-east-2.amazonaws.com
# 3) admin    → :8091  (microservicio administrador de RabbitMQ)
cd pedidos360-admin && ..\pedidos360-backend\mvnw.cmd package && java -jar target\pedidos360-admin.jar
# 4) frontend → :4200
cd pedidos360-front && npm start
```

Atajo: `powershell -ExecutionPolicy Bypass -File infra\scripts\restart-services.ps1 -Start`
levanta RabbitMQ, backend, BFF, admin y SPA y verifica los puertos.

## Microservicio administrador de RabbitMQ (:8091)

| Endpoint | Método | Descripción | Rol |
|---|---|---|---|
| `/health` | GET | Estado del servicio | Público |
| `/admin/queues` | GET | Lista colas (mensajes, consumidores, estado) | PEDIDOS_ADMIN |
| `/admin/queues` | POST | Crea (declara) una cola | PEDIDOS_ADMIN |
| `/admin/queues/{nombre}` | DELETE | Elimina una cola | PEDIDOS_ADMIN |
| `/admin/exchanges` | POST | Crea un exchange (direct/topic/fanout/headers) | PEDIDOS_ADMIN |
| `/admin/exchanges/{nombre}` | DELETE | Elimina un exchange | PEDIDOS_ADMIN |
| `/admin/bindings` | POST | Vincula cola↔exchange con routing key | PEDIDOS_ADMIN |
| `/admin/bindings` | DELETE | Desvincula cola↔exchange | PEDIDOS_ADMIN |
| `/admin/dlq` | GET | Lista solo las DLQ | PEDIDOS_ADMIN |
| `/admin/queues/{nombre}/messages` | GET | Espía mensajes (sin consumir) | PEDIDOS_ADMIN |
| `/admin/queues/{nombre}/messages` | DELETE | Purga una cola | PEDIDOS_ADMIN |
| `/admin/eventos` | POST | Publica un evento en un dominio | PEDIDOS_ADMIN |

La creación/eliminación de topología se encapsula en `RabbitAdminService` (`AmqpAdmin`);
entradas validadas con DTO (`ColaRequest`, `ExchangeRequest`, `BindingRequest`).

### Microservicio administrador de Kafka (:8091)

| Endpoint | Método | Descripción | Rol |
|---|---|---|---|
| `/admin/kafka/topics` | GET | Lista tópicos (particiones, RF, retención, cleanup) | PEDIDOS_ADMIN |
| `/admin/kafka/topics` | POST | Crea un tópico | PEDIDOS_ADMIN |
| `/admin/kafka/topics/{nombre}` | GET | Detalle de un tópico | PEDIDOS_ADMIN |
| `/admin/kafka/topics/{nombre}/config` | GET | Configuración del tópico | PEDIDOS_ADMIN |
| `/admin/kafka/topics/{nombre}` | PUT | Actualiza configuración / aumenta particiones | PEDIDOS_ADMIN |
| `/admin/kafka/topics/{nombre}` | DELETE | Elimina un tópico | PEDIDOS_ADMIN |
| `/admin/kafka/groups` | GET | Lista consumer groups (estado y miembros) | PEDIDOS_ADMIN |
| `/admin/kafka/groups/{groupId}` | GET | Detalle de un consumer group | PEDIDOS_ADMIN |
| `/admin/kafka/eventos` | POST | Publica un evento de prueba (contrato del DTO) | PEDIDOS_ADMIN |

La gestión se encapsula en `KafkaAdminService` (`AdminClient`); las entradas se
validan con DTOs (`TopicRequest`, `TopicConfigRequest`, `KafkaEventoRequest`).

Abrir **http://localhost:4200**, login con `maria@` o `jose@` (clave entregada),
ver Dashboard (claims/roles + botón copiar token) y Pedidos.

## Endpoints por rol (RBAC)

| Endpoint | Método | Permiso |
|---|---|---|
| `/api/pedidos` | GET | Autenticado |
| `/api/pedidos/{id}` | GET | Autenticado |
| `/api/pedidos` | POST | ADMIN o VENDEDOR |
| `/api/pedidos/{id}/estado` | PATCH | ADMIN |
| `/api/pedidos/{id}` | DELETE | ADMIN |
| `/health` | GET | Público |

Matriz verificada con token real: sin token → **401**; maria en PATCH/DELETE → **403**;
jose en PATCH → **200** y DELETE → **204**; GET/POST → **200/201** con JSON.

## Evidencias y defensa

Ver `docs/GUIA-DEFENSA.txt` (todo el proyecto para defender, incluye cada indicador
de las rúbricas EP1/EP2 y los comandos de demo). Capturas pendientes marcadas como
`[CAPTURA]` en `docs/presentacion-EP2.md`.

- EP3/EP4: `docs/rubrica-ep3-ep4-dsy1107.md` y `docs/evidencias/mq/`.
- EP5: `docs/rubrica-ep5-dsy1107.md` y `docs/evidencias/kafka/` (tópicos, grupos,
  publicación, consumo y DLT). Reproducible con:

```powershell
powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1
```

## Tests

```bash
cd pedidos360-backend && mvnw.cmd test   # 6 tests (401/403/roles/CRUD + Kafka desactivado en tests)
cd pedidos360-bff && mvnw.cmd test       # 5 tests (forward + 401)
# admin (17 tests: 12 RabbitMQ + 5 Kafka; requiere RabbitMQ local en :5672/:15672)
cd pedidos360-admin && ..\pedidos360-backend\mvnw.cmd -Dtest=AdminControllerIT test
```

> `AdminControllerIT` se ejecuta explícitamente con `-Dtest` porque su nombre no
> coincide con el patrón por defecto de Surefire (`*Test`). Dentro de un contenedor
> Maven, RabbitMQ se alcanza con `-e RABBITMQ_HOST=host.docker.internal` y
> `-e RABBITMQ_MGMT_URL=http://host.docker.internal:15672`.

Total verificado: **23 tests OK** (6 backend + 17 admin).


## Swagger / OpenAPI 3

- **UI:** http://localhost:8090/swagger-ui.html
- **JSON:** http://localhost:8090/v3/api-docs
- Esquema **`bearerAuth`**: pega un access token de Azure AD en **Authorize**.
- Dependencia `springdoc-openapi-starter-webmvc-ui`; rutas `/swagger-ui/**` y `/v3/api-docs/**` son públicas; los endpoints `/api/**` siguen exigiendo JWT + roles.
- Endpoints documentados: `GET /api/pedidos`, `GET /api/pedidos/{id}`, `POST /api/pedidos`, `PATCH /api/pedidos/{id}/estado`, `DELETE /api/pedidos/{id}` (cancela), `GET /health`.
