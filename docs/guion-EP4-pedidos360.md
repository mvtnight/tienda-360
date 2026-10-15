# Guion de presentación — EP4 Pedidos360 (DSY1107)

> Duración objetivo: **8 minutos** (rango permitido 5–10 min). Presentación **grupal**
> con fundamentación individual. En cada bloque: qué mostrar, cómo, y el indicador de
> rúbrica que cubre. Sustituir `[CAPTURA]` por la imagen/evidencia correspondiente.

## 0. Apertura (30 s)

> "Pedidos360 es un sistema compuesto por una SPA Angular, un BFF y microservicios
> Spring Boot, todo orquestado con **Docker Compose** en local. En la etapa 3
> incorporamos **RabbitMQ** para mensajería asíncrona desacoplada y un
> **microservicio administrador** de la mensajería, sin afectar la lógica existente."

> La versión en AWS (API Manager, ALB+EC2, CloudFront) se demostró en EP2 y quedó
> registrada en `docs/evidencias/`; esta presentación corre **100% en Docker local**.

Slides sugeridas: portada, integrantes, stack (Angular, Spring Boot, Azure AD, Docker, RabbitMQ).

## 1. Arquitectura general (1 min)

- Mostrar el diagrama del `README.md` (flujo login → BFF → API Manager → backend).
- Mencionar los módulos: `pedidos360-front` (4200), `pedidos360-bff` (8085),
  `pedidos360-backend` (8090), `pedidos360-admin` (8091).
- Código: `pedidos360-backend/.../config/RabbitConfig.java` (topología centralizada).

## 2. IDaaS — Tenant y usuarios (1 min)

- Abrir Azure Portal → **Microsoft Entra ID** → Overview: tenant
  `0b4bca41-b3f5-427c-aeac-2dbcd055f91d`, dominio `matiaspulgar.onmicrosoft.com`. `[CAPTURA]`
- **Users**: mostrar `maria@…` (PEDIDOS_VENDEDOR) y `jose@…` (PEDIDOS_ADMIN). `[CAPTURA]`
- App registrations: SPA (`54b906c8-…`, redirect `localhost:4200` + CloudFront) y
  API `pedidos-api` (`6da3f8f4-…`, scope `access_as_user`, roles app). `[CAPTURA]`

> **Rúbrica EP4:** "creación del tenant en IDaaS y la existencia de usuarios registrados".

## 3. Login OAuth 2.0 / OpenID Connect → JWT (1 min)

- `docker compose up --build -d` (raíz del repo) → http://localhost:4200 → botón **Login** (Authorization Code + PKCE con MSAL v5).
- Tras el login, Dashboard muestra **claims** y el botón **Copiar access_token**. `[CAPTURA]`
- Pegar el token (o parte) y señalar `iss` (`sts.windows.net/<tenant>/`), `aud`
  (`api://6da3f8f4-…`) y `roles`.

> **Rúbrica EP4:** "el frontend utiliza OAuth 2.0/OpenID Connect para iniciar sesión y
> obtener un JWT válido".

## 4. API Manager (evidencia EP2) y stack en Docker (1 min)

El API Manager es un requisito del EP4 que ya se demostró en la entrega anterior:
su evidencia (rutas, JWT authorizer, stage `$default`, endpoint) está archivada en
`docs/evidencias/` y `docs/api-manager-aws-consola.md`. Esos recursos de AWS fueron
dados de baja; esta demo corre **en Docker**.

- Mostrar el stack completo corriendo: `docker compose ps` →
  `pedidos360-rabbitmq-node1/2`, `pedidos360-backend`, `pedidos360-bff`,
  `pedidos360-admin`, `pedidos360-front`. `[CAPTURA]`
- **Topología Docker** (`docker-compose.yml`): imágenes multi-stage
  (`maven:3.9-eclipse-temurin-21` → `eclipse-temurin:21-jre`) para backend/BFF/admin
  y `node:22-alpine` → `nginx:alpine` para la SPA (config Angular `local`).
- En local, el BFF y el backend validan el **mismo JWT** de Azure que validaba el API
  Manager (mismos issuer/audience), por lo que la lógica de validación es idéntica.

> **Rúbrica EP4:** "instancia de API Manager en funcionamiento" (evidencia EP2),
> "el frontend consume los endpoints del backend" (en local vía BFF),
> "backend y frontend desplegados, activos e integrados" (Docker).

## 5. El API Manager valida el JWT (1 min)

Ejecutar (PowerShell) contra el **BFF local** (`http://localhost:8085/bff/pedidos`):

- Sin token → **401** (el BFF corta antes de reenviar). `[CAPTURA]`
- Con token **válido** (ROPC de `maria`) → **200** y JSON de pedidos. `[CAPTURA]`
- Con **token inválido/issuer falso** → **401**. `[CAPTURA]`

> **Rúbrica EP4:** "el API Manager valida JWT, rechazando peticiones inválidas y
> aceptando las correctas". Ver `docs/evidencias/resumen.json` (matriz 12/12).

## 6. Backend, BFF, admin y SPA levantados con Docker (1 min)

- **SPA (nginx)**: http://localhost:4200 (incógnito). `[CAPTURA]`
- **Contenedores**: `docker compose ps` → los 6 servicios en `Up`. `[CAPTURA]`
- **Health**: backend http://localhost:8090/health, admin http://localhost:8091/health,
  BFF http://localhost:8085/bff/pedidos (401 sin token). `[CAPTURA]`
- Request originado desde la SPA al BFF (pestaña Network del navegador). `[CAPTURA]`

> **Rúbrica EP4:** "el backend y el frontend están desplegados, activos e integrados"
> (en Docker local).

## 7. RabbitMQ en Docker: clúster, colas y exchanges (1.5 min)

- **docker-compose levantando RabbitMQ** (2 nodos): `[CAPTURA]` de `docker compose ps`
  mostrando `pedidos360-rabbitmq-node1-1` (healthy) y `pedidos360-rabbitmq-node2-1`,
  o `docker compose exec rabbitmq-node1 rabbitmqctl cluster_status`.
- **Dos nodos en clúster**: UI → *Nodes* → `rabbit@rabbitmq-node1` y
  `rabbit@rabbitmq-node2` (UI: http://localhost:15672 · admin/admin). `[CAPTURA]`
- **Tres colas + DLQ**: UI → *Queues and Streams*:
  `notificaciones.pedidos` (+`.dlq`), `documentos.pedidos` (+`.dlq`), `tickets.pedidos` (+`.dlq`). `[CAPTURA]`
- **Exchanges direct y topic**: UI → *Exchanges*: `pedido.notificacion` (direct),
  `pedido.documento` y `ticket` (topic), con sus bindings. `[CAPTURA]`

> **Rúbrica EP4:** "dos nodos RabbitMQ en clúster", "tres colas con sus DLQ",
> "exchanges direct y topic", "docker-compose levantando servicios de RabbitMQ".

## 8. Mensajería en vivo (1 min)

1. En la SPA, **crear un pedido** con total ≥ 1000.
2. Mostrar en la UI de RabbitMQ el paso por las colas (mensajes publicados/consumidos):
   notificación → documento → ticket.
3. **Demo DLQ**: publicar un evento con `FORZAR_DLQ` (desde el admin o el backend) y
   mostrar el mensaje en `notificaciones.pedidos.dlq` tras 3 reintentos. `[CAPTURA]`

> **Rúbrica EP3/EP4:** ACK manual + reintentos + DLQ (consumidores `@RabbitListener`
> en `pedidos360-backend/.../messaging/`).

## 9. Microservicio administrador de RabbitMQ (1 min)

Mostrar llamadas REST (Postman/PowerShell) al admin `:8091` con token de `jose`:

- `POST /admin/queues` → **201** crea cola; `DELETE /admin/queues/{nombre}` → **200**. `[CAPTURA]`
- `POST /admin/exchanges` (`type=topic`) → **201**; `DELETE /admin/exchanges/{nombre}`. `[CAPTURA]`
- `POST /admin/bindings` / `DELETE /admin/bindings`. `[CAPTURA]`
- Validación: `POST /admin/queues` con nombre inválido → **400** con detalle por campo. `[CAPTURA]`
- Sin token / sin rol → **401/403**.

> **Rúbrica EP3:** API REST admin (13%), encapsulación en `RabbitAdminService` (10%),
> validación con DTO (7%).

## 10. Cierre (30 s)

- Repaso del hilo: IDaaS → JWT → API Manager → backend → **RabbitMQ desacoplado** → admin.
- Buenas prácticas: nombres centralizados, separación negocio/mensajería, fail-safe,
  ACK manual y DLQ.
- Preguntas.

## Checklist rápido antes de presentar

- [ ] Stack Docker arriba: `docker compose ps` → 6 contenedores `Up`.
- [ ] Backend `:8090`, admin `:8091`, BFF `:8085`, SPA `:4200`, RabbitMQ UI `:15672`/`:15673`.
- [ ] Token de `jose` (admin) y `maria` (vendedor) a mano.
- [ ] Evidencia del API Manager (EP2) disponible en `docs/evidencias/`.
- [ ] Capturas `[CAPTURA]` recopiladas en `docs/evidencias/img/`.
