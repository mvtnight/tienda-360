# Guion simplificado · Demo visual EFT (≤ 8 min)

**Idea:** casi todo se muestra haciendo clic. La SPA para el login y los pedidos, la UI de
RabbitMQ para colas/DLQ, la UI de Kafka para tópicos/DLT y Swagger para el microservicio admin.
Solo hay **un** momento de terminal (opcional) para cambiar al clúster 3+3.

**Reparto:** A = login, pedidos y RabbitMQ. B = Kafka, admin y clúster 3+3. Ambos abren y cierran.

---

## Antes de grabar (5 minutos, fuera de cámara)

1. Stack base arriba:
   ```powershell
   docker compose up -d
   docker compose ps
   ```
2. Abre estas pestañas en orden (así no improvisas):
   1. SPA: <http://localhost:4200>
   2. RabbitMQ: <http://localhost:15672> (`admin` / `admin`)
   3. Kafka UI: <http://localhost:8086>
   4. Swagger admin: <http://localhost:8091/swagger-ui.html>
3. Limpia la DLQ para que el contador empiece en cero:
   Rabbit UI → **Queues** → `notificaciones.pedidos.dlq` → **Purge Messages**.
4. Prueba una vez el login y el botón de copiar token (no lo muestres).

> Si vas a grabar el EP6 en una segunda toma, recién ahí detén el stack base y levanta EP6
> (comandos al final). Hazlo fuera de cámara.

---

## Toma 1 · Stack base (5:30)

### 0:00–0:30 · Apertura (A y B en cámara)

- A: “Somos [A] y [B]. Pedidos360 es una tienda con login corporativo, pedidos y mensajería,
  todo corriendo en Docker local.”
- B: “Vamos a mostrar el login, un pedido real, la cola de fallos de RabbitMQ, el flujo de
  Kafka, el microservicio admin y el clúster de 3 brokers.”

### 0:30–1:30 · Login con IDaaS (A)

1. En la SPA, clic en **Ingresar a la plataforma**.
2. Muestra la pantalla de Microsoft y vuelve a la SPA.
3. Señala el nombre del usuario y el rol **PEDIDOS_ADMIN**.

Frase simple: “La contraseña la valida Microsoft; la aplicación solo recibe un token firmado.”

### 1:30–2:30 · Crear y mover un pedido (A)

1. **Pedidos** → **Nuevo pedido**.
2. Cliente `Demo EFT`, email `demo@acme.com`, dos ítems, total `19990`.
3. Guarda y muestra la fila en la tabla.
4. Cambia el estado a **EN_PREPARACION**.

Frase simple: “Cada cambio del pedido dispara un aviso por RabbitMQ y un evento para Kafka.”

### 2:30–3:40 · RabbitMQ: colas y DLQ (A) — solo clics

1. Pestaña RabbitMQ → **Overview**: señala los **2 nodos** del clúster.
2. **Queues**: muestra las 3 colas y sus 3 `.dlq`.
3. **Exchanges** → `pedido.notificacion` → **Publish message**.
   - Routing key: `pedido.notificacion`
   - Payload:
     ```json
     {"tipo":"pedido.creado","pedidoId":9001,"cliente":"Demo EFT","email":"demo@acme.com","estado":"RECIBIDO","total":15990,"detalle":"fallo controlado FORZAR_DLQ"}
     ```
   - **Publish message**.
4. Vuelve a **Queues** → refresca → `notificaciones.pedidos.dlq` subió a 1. Ábrela y muestra
   el mensaje con `detalle`.

Frase simple: “El consumidor reintenta 3 veces; si sigue fallando, el mensaje no se pierde:
queda en la cola de mensajes fallidos, la DLQ.”

> **Alternativa sin escribir JSON (más simple):** en Swagger admin, `POST /admin/eventos` con
> `dominio=NOTIFICACIONES`, `tipo=pedido.creado`, `pedidoId=9001`, `cliente=Demo EFT`,
> `email=demo@acme.com`, `total=15990`, `forzarDlq=true` y **Execute**.
> Luego refresca la cola DLQ en Rabbit UI. El resultado es el mismo.

### 3:40–4:50 · Kafka: eventos y DLT (B) — solo clics

1. Pestaña Kafka UI → cluster `pedidos360-local`.
2. **Topics** → `pedidos360.pedido.eventos` → **Messages**: se ven los eventos del pedido.
3. **Produce Message**:
   - Key: `9301`
   - Value:
     ```json
     {"tipo":"pedido.creado","pedidoId":9301,"cliente":"Demo EFT","email":"demo@acme.com","estado":"RECIBIDO","total":15990,"detalle":"evento normal"}
     ```
4. Repite con Key `9302` y `detalle":"FORZAR_KAFKA_DLT"`.
5. **Topics** → `pedidos360.pedido.eventos.DLT` → **Messages**: aparece el evento 9302.
6. **Consumers** → `pedidos360-analitica`: lag 0.

Frase simple: “Kafka es el diario de lo que pasó: sirve para analítica y auditoría. Si un evento
falla, se reintenta y termina en el DLT.”

> **Alternativa sin escribir JSON:** en Swagger admin, `POST /admin/kafka/eventos` con
> `topic=pedidos360.pedido.eventos`, `key=9302`, `tipo=pedido.creado`, `pedidoId=9302`,
> `detalle=FORZAR_KAFKA_DLT` y **Execute**. Refresca el DLT en Kafka UI para verlo.

### 4:50–5:30 · Microservicio admin (B) — Swagger visual

1. Pestaña Swagger admin (`:8091`).
2. En la SPA: **Ir al panel** → **Copiar access_token**.
3. En Swagger: **Authorize** → pega el token → **Authorize**.
4. Ejecuta:
   - `GET /admin/queues` → 6 colas.
   - `GET /admin/dlq` → 3 DLQ.
   - `GET /admin/kafka/topics` → 4 tópicos.
5. Señala que es **un solo microservicio** que administra RabbitMQ y Kafka.

Frase simple: “El admin es el panel de control interno: lista colas, DLQ y tópicos, y puede
publicar eventos de prueba.”

---

## Toma 2 · Clúster Kafka 3+3 (2:00)

> Prepara esto fuera de cámara: detén el stack base y levanta EP6.

```powershell
docker compose stop
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d
```

### 5:30–6:00 · Cambio de escena (B)

- Rótulo en edición: “Clúster Kafka 3 Zookeeper + 3 brokers”.
- Pestaña Kafka UI EP6: <http://localhost:8087>.

### 6:00–7:00 · Mostrar el 3+3 (B)

1. **Brokers**: 3 brokers en línea.
2. **Topics** → `pedidos360.pedido.eventos`:
   - 3 particiones.
   - Réplicas: 3.
   - Las 3 réplicas en sincronía (ISR 1, 2, 3).
3. Repite con `pedidos360.pedido.auditoria`.

Frase simple: “Cada dato está en 3 brokers. Si se cae uno, no se pierde nada: quedan 2 copias,
que es el mínimo que exige la configuración.”

### 7:00–7:30 · Cierre (A y B)

- A: “Entregamos dos repos, los compose de RabbitMQ y Kafka 3+3, `.env.example` y READMEs.”
- B: “Todo queda reproducible en Docker local. Gracias.”

---

## Ayudas para explicar sin tecnicismos

| Concepto | Frase corta |
|---|---|
| IDaaS / token | “Microsoft dice quién eres; la app recibe un pase firmado.” |
| RabbitMQ | “Mesa de despacho: entrega avisos y reintenta si algo falla.” |
| DLQ | “Bandeja de casos fallidos: nada se pierde.” |
| Kafka | “Diario de eventos: sirve para estadísticas y auditoría.” |
| DLT | “Bandeja de eventos que no se pudieron procesar.” |
| Consumer group | “Varios workers repartiéndose el trabajo sin repetirlo.” |
| RF 3 / ISR | “Tres copias de cada dato, todas al día.” |
| Admin | “Panel interno para ver y operar las colas y los tópicos.” |

## Plan B

- **Login lento:** ten una segunda ventana ya logueada y muestra el dashboard; explica el redirect.
- **DLQ no sube:** refresca la página; verifica que publicaste en el exchange `pedido.notificacion`.
- **Swagger 401:** vuelve a **Authorize** y pega el token de nuevo (duran ~1 hora).
- **Kafka UI no muestra el DLT:** refresca el tópico; el consumidor tarda unos segundos en reintentar.
- **8087 lento o tópicos sin ISR completo:** el clúster quedó con estado viejo. Recrea con volúmenes
  limpios (no hay datos que conservar):
  ```powershell
  docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml down -v
  docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d
  ```
- **No corras EP5 y EP6 a la vez:** comparten los 3,5 GiB de Docker y ambas UIs se ponen lentas.
- **Docker lento:** cierra navegador/apps pesadas antes de grabar; el equipo tiene 3,5 GiB para Docker.

## Orden de pestañas para grabar

1. SPA → login y pedidos.
2. RabbitMQ → colas y DLQ.
3. Kafka UI base → eventos y DLT.
4. Swagger admin → colas/tópicos.
5. (Toma 2) Kafka UI EP6 → 3 brokers.
