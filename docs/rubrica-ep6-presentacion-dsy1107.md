# Rúbrica EP6 · Presentación · Alineación con Pedidos360

> Pauta oficial: `docs/pauta-evaluacion-ep6-presentacion.pdf` (+ versión Markdown
> `docs/pauta-evaluacion-ep6-presentacion.md`).
> Evaluación Parcial N° 6 · **DSY1107 Desarrollo Cloud Native I** · 18% · Presentación 100% · 5–10 min.
> Autoevaluación honesta: **nivel estimado**, **evidencia en el repo/stack**, **brecha** y **recomendación**.

## Contexto del proyecto vs. la pauta

Pedidos360 está hoy **100 % en Docker local** (no se reactiva AWS) y cierra **EP5 (Kafka) 9/9**.
La pauta EP6 (Presentación) además re-lista requisitos de **nube** (API Manager, IDaaS, despliegue cloud),
**RabbitMQ clúster + DLQ**, y exige un **Kafka con 3 Zookeeper + 3 brokers + 2 tópicos con 3 particiones + 3 réplicas**.
Abajo se marca qué se cumple **localmente**, qué está **documentado** y qué **queda pendiente** para el 100 %.

## Indicadores (ponderación oficial)

### 1 · Arquitectura Kafka + Docker Compose · 10 %

- **Estado:** Kafka **single-node** local (`confluentinc/cp-kafka` + `cp-zookeeper`) en `docker-compose.yml`;
  producción/consumo + administración implementados; no hay **3 Zookeeper + 3 brokers**.
- **Evidencia:** `docker-compose.yml`, `pedidos360-backend/.../config/KafkaConfig.java`, `docs/evidencias/kafka/`.
- **Nivel estimado:** aceptable (60 %) — rol de nodos puede explicarse, pero no se demuestra HA real con 3+3.
- **Brecha:** `kafka`/`zookeeper` son servicios únicos; replicación = 1.
- **Recomendación:** ver § "Brechas y ruta al 100 %".

### 2 · Dos tópicos con 3 particiones + 3 réplicas · 10 %

- **Estado:** **2 tópicos** (`pedidos360.pedido.eventos`, `pedidos360.pedido.auditoria`) + DLTs.
  Particiones **3 (eventos) / 2 (auditoría)**; **réplicas = 1**; retention **7 d `delete`** vs **30 d `compact`**.
- **Evidencia:** `KafkaTopics.java`, `KafkaConfig.topic*`, `docs/rubrica-ep5-dsy1107.md`.
- **Nivel estimado:** aceptable (60 %).
- **Brecha:** la pauta pide **3 particiones + 3 réplicas** en ambos tópicos y nuestra auditoría usa 2 particiones
  (intencional: snapshot compact por `pedidoId`, 2 grupos). Con **1 broker** no se puede réplica 3.
- **Recomendación:** en un clúster de 3 brokers, `replicas(3)` y `auditoria` `partitions(3)`; o documentar la justificación.

### 3 · Kafka UI + Docker Compose · 5 %

- **Estado:** `kafka-ui` (`provectuslabs/kafka-ui`) en compose, `http://localhost:8086`.
- **Evidencia:** `docker-compose.yml`, `docs/evidencias/kafka/`.
- **Nivel estimado:** buen (80 %).
- **Brecha conocida:** vista `consumer-groups` de Kafka-ui da 404; se usa **CLI `kafka-consumer-groups`** o el
  microservicio admin (`/admin/kafka/groups`) como alternativa. Brokers/tópicos/particiones/mensajes sí se ven.

### 4 · Producción y consumo de eventos entre microservicios · 12 %

- **Estado:** **productor** `EventoKafkaPublisher`; **consumidores** `@KafkaListener` `PedidoStreamListener` +
  `AuditoriaStreamService`; consumer groups `pedidos360-analitica` / `pedidos360-auditoria`; flujo `REST → BD →
  RabbitMQ + Kafka`. Kafka **complementa** RabbitMQ sin reemplazarlo.
- **Evidencia:** `PedidoService`, `messaging/kafka/*`, `service/StreamAnaliticaService`, `service/AuditoriaStreamService`.
- **Nivel estimado:** **muy bueno (100 %)**.

### 5 · Diseño de eventos · 6 %

- **Estado:** DTO `PedidoStreamEvento` (`tipo`, `pedidoId`, `cliente`, `email`, `estado`, `total`, `ocurridoEn`,
  `detalle`, `key=pedidoId`); eventos `pedido.creado/estado/cancelado`; key por `pedidoId` garantiza orden por pedido
  y datos suficientes para los casos de uso.
- **Evidencia:** `messaging/kafka/PedidoStreamEvento`, `docs/evidencias/kafka/resumen.md`.
- **Nivel estimado:** **muy bueno (100 %)**.

### 6 · Reacción a nuevos eventos (tiempo real / cuasi real) · 12 %

- **Estado:** consumidores procesan eventos en tiempo real; `@KafkaListener` + `DefaultErrorHandler`
  (`FixedBackOff(1000,3)`) + `DeadLetterPublishingRecoverer` (**DLT**, partición 0); demo `FORZAR_KAFKA_DLT`.
  El cambio de estado real se dispara por REST y luego se emite el evento; los consumidores reaccionan (hoy: log +
  analítica; no re-actualizan la BD automáticamente).
- **Evidencia:** `KafkaConfig`, `service/StreamAnaliticaService`, `service/AuditoriaStreamService`,
  `docs/evidencias/kafka/`.
- **Nivel estimado:** buen (80 %).
- **Brecha:** no hay un consumidor que **actualice estado/trigger de negocio** puramente por evento (solo reacción
  observable + DLT). Fácil de mostrar con el panel + `kafka-ui`.
- **Recomendación:** añadir un listener que, p. ej., recalcule un read-model de analítica o dispare notificaciones
  desde el evento, sin escribir en la tabla de pedidos (evitar bucles).

### 7 · Administración Kafka · 15 %

- **Estado:** particiones, réplicas (1), retention, cleanup `delete`/`compact`, consumer groups, offsets;
  **microservicio admin** REST `/admin/kafka/**` (`KafkaAdminService`, `AdminClient`) para crear/listar tópicos,
  configuraciones, grupos, miembros y publicar eventos; CLI. `spring.kafka.*` configurado.
- **Evidencia:** `pedidos360-admin`, `docs/rubrica-ep5-dsy1107.md`, `infra/scripts/evidencias-kafka.ps1`.
- **Nivel estimado:** buen (80 %).
- **Brecha:** réplicas=1; falta operar un clúster real.
- **Recomendación:** probar ISR/failover con 3 brokers.

### 8 · Supervisión: offsets, lag, distribución · 15 %

- **Estado:** **Kafka-ui** + **CLI `kafka-consumer-groups --describe`**; verificado **LAG=0** y 2 miembros por grupo;
  offsets de tópico/DLT; `docs/evidencias/kafka/`.
- **Evidencia:** `docs/rubrica-ep5-dsy1107.md`, `infra/scripts/evidencias-kafka.ps1`.
- **Nivel estimado:** buen (80 %).
- **Brecha:** Kafka-ui consumer-groups 404 (usar CLI/admin); sin alertas externas de lag.
- **Recomendación:** exponer un panel de lag desde `/admin/kafka/groups` o Prometheus/Grafana.

### 9 · Casos de uso de streaming + ajuste de tópicos/grupos/retención · 15 %

- **Estado:** casos definidos: **analítica** (`pedidos360.pedido.eventos`, `delete` 7 d, key `pedidoId`, 3 particiones)
  y **auditoría/snapshot** (`pedidos360.pedido.auditoria`, `compact` 30 d, 2 particiones, último estado por `pedidoId`);
  DLTs; grupos por consumidor; complementa RabbitMQ transaccional.
- **Evidencia:** `KafkaTopics`, `docs/rubrica-ep5-dsy1107.md`, `docs/GUIA-DEFENSA.txt`.
- **Nivel estimado:** buen (80 %).
- **Brecha:** no 3 réplicas; `auditoria` 2 particiones (justificable por snapshot compact).
- **Recomendación:** justificar o migrar a 3/3 + 3 brokers.

---

## Cumplimiento de "elementos que debe incluir la presentación" (pauta pág. 3)

| Requisito | Estado Pedidos360 | Nota |
|---|---|---|
| API Manager en cloud + creación | `docs/api-manager-aws-consola.md`; **AWS dado de baja** | local: **BFF** valida JWT; cloud no activo (requisito del usuario) |
| API Manager → backend | `PEDIDOS_API_URL`; documentado | local `http://localhost:8090` |
| Frontend consume endpoints vía API Manager | local: vía **BFF**; `environment.apiGateway` apunta a API Manager en prod | local = BFF |
| API Manager valida JWT (401/403) | BFF `JwtDecoderConfig` + backend `JwtDecoderConfig`; `/api/pedidos` sin token = **401** | API Manager en cloud tendría autorizador JWT |
| Tenant IDaaS + usuarios | **Azure AD / Entra ID** tenant `0b4bca41…`, roles `PEDIDOS_*` | usuarios `maria`/`jose@…`; no se muestra consola cloud offline |
| OAuth2.0/OIDC login + JWT | **MSAL v5 Authorization Code + PKCE** | scope `api://…/access_as_user` |
| Backend + frontend en cloud activos | **local Docker** | cloud dado de baja; no se reactiva |
| 2 nodos RabbitMQ + clúster | `rabbitmq-node1/node2` | **EP3**, clúster 2 nodos |
| 3 colas + DLQ | `notificaciones.pedidos`, `documentos.pedidos`, `tickets.pedidos` + `*.dlq` | **EP3**, 3 + 3 DLQ |
| Exchanges direct + topic | `pedido.notificacion` (direct), `pedido.documento`/`ticket` (topic) + `.dlx` | **EP3** |
| docker-compose cloud RabbitMQ/Kafka | `docker-compose.yml` local | cloud no activo |
| Kafka-ui: **2 tópicos, 3 particiones, 3 réplicas** | 2 tópicos; **3/2 particiones; réplicas 1** | ver brecha |
| Presentación 5–10 min, orden + lenguaje técnico | `docs/GUIA-DEFENSA.txt` | guion EP5 + pauta EP6 |

## Reconciliación EP5 vs. EP6 (importante para la defensa)

- **Pedidos EP5 (ya cerrado 9/9):** 2 tópicos, particiones **3 + 2**, **réplicas 1**, single-node, retention **7 d
  delete / 30 d compact**, DLT 1 partición. No es un conflicto "bug": es una **decisión documentada** para
  **Docker local single-broker** sin sacrificar orden por `pedidoId`.
- **EP6 pide** 2 tópicos **3 + 3**, **3 réplicas**, **3 Zookeeper + 3 brokers**, **Kafka-ui**, y (para el informe
  completo) **API Manager + IDaaS + despliegue cloud**. Son **requisitos de la pauta EP6**, **no** un error de EP5.
- **Regla actual del proyecto:** **100 % Docker local, no reactivar AWS**. Por eso se prioriza lo demostrable local.

## Brechas y ruta al 100 % (si se quiere EP6 completo)

1. **Clúster Kafka real:** 3 Zookeeper + 3 brokers (compose `kafka-cluster`), `replicas(3)` en `KafkaConfig`,
   `KAFKA_BOOTSTRAP_SERVERS=kafka1,kafka2,kafka3`; mostrar ISR/failover + lag.
2. **Tópicos 3 + 3:** `EVENTOS_PARTICIONES=3`, `AUDITORIA_PARTICIONES=3`, `REPLICACION=3`.
3. **Kafka-ui consumer-groups:** verificar página o usar CLI/`/admin/kafka/groups`.
4. **Reacción por evento:** listener que actualice un **read-model**/dispare notificaciones sin re-escribir `pedidos`.
5. **Cloud (opcional, contradice requisito local):** API Manager + IDaaS + despliegue; hoy **BFF local** + docs.
6. **Observabilidad:** panel de offsets/lag + alertas.

## Evidencia ya generada

- `docs/rubrica-ep5-dsy1107.md` — **EP5 9/9 (100 %)**.
- `docs/evidencias/kafka/` + `infra/scripts/evidencias-kafka.ps1` — reproducible.
- `docs/pauta-evaluacion-ep6-presentacion.pdf` / `.md` — pauta incorporada.
- Swagger: `http://localhost:8090/swagger-ui.html`, `/v3/api-docs`.
