# Guion del video · Evaluación Final Transversal DSY1107

> **Versión recomendada:** `guion-video-simple.md`. Este documento queda como guion detallado
> de respaldo (con comandos `curl`/CLI); la versión simple hace la demo casi solo con clics.

**Duración objetivo:** 7 min 30 s (máximo 8 min).
**Formato:** dos tomas separadas por el límite de RAM del equipo (3,5 GiB en Docker), unidas con rótulos.
**Integrantes:** A y B participan con voz y cámara/pantalla; ambos aparecen al inicio y al cierre.

---

## Antes de grabar (checklist)

1. Cerrar apps pesadas y verificar Docker:
   ```powershell
   docker info --format "{{.ServerVersion}} mem={{.MemTotal}}"
   ```
2. Levantar el stack base y esperar health:
   ```powershell
   docker compose up -d
   docker compose ps
   ```
3. Verificar servicios:
   ```powershell
   irm http://localhost:4200/ -UseBasicParsing | % StatusCode
   irm http://localhost:8090/health
   irm http://localhost:8085/health
   irm http://localhost:8091/health
   ```
4. Abrir pestañas: SPA `:4200`, Swagger `:8090/swagger-ui.html`, admin `:8091` (Swagger o REST), Rabbit `:15672`, Kafka-ui `:8086`.
5. Login con `jose@matiaspulgar.onmicrosoft.com` (ADMIN) y copiar el `access_token` desde la SPA.
6. Guardar el token en la sesión de PowerShell:
   ```powershell
   $TOKEN = "eyJ..."
   $H = @{ Authorization = "Bearer $TOKEN" }
   ```
7. Limpiar estado de demo (opcional, para que los contadores empiecen en cero):
   ```powershell
   docker exec pedidos360-rabbitmq-node1-1 rabbitmqctl purge_queue notificaciones.pedidos
   docker exec pedidos360-rabbitmq-node1-1 rabbitmqctl purge_queue notificaciones.pedidos.dlq
   ```
8. Probar una vez los POST del admin y confirmar que responden 200/201.

---

## Toma 1 · Plataforma, IDaaS, RabbitMQ y Kafka (5:45)

### 0:00–0:30 · Presentación (A)
- A en cámara: “Somos [A] y [B]. Pedidos360 es una plataforma logística cloud-native con Angular, Spring Boot, RabbitMQ y Kafka. Todo corre en Docker local.”
- Mostrar diagrama del README o del PPT (SPA → BFF → backend → RabbitMQ/Kafka).

### 0:30–1:30 · Login con IDaaS (A)
- Abrir `http://localhost:4200`, clic en **Iniciar sesión**.
- Mostrar el redirect a `login.microsoftonline.com` y volver a la SPA.
- Mostrar el dashboard con el usuario y el rol `PEDIDOS_ADMIN`.
- Mostrar el botón **Copiar access_token** y pegar solo el inicio del token (no completo).
- Frase: “El token lo validan el BFF y el backend con JWKS, issuer, audience y expiración”.

### 1:30–3:00 · RabbitMQ: colas, DLQ y admin (A)
1. Crear un pedido normal desde la SPA (cliente `Demo EFT`, total 15990).
2. Mostrar el clúster y las colas:
   ```powershell
   docker exec pedidos360-rabbitmq-node1-1 rabbitmqctl cluster_status
   docker exec pedidos360-rabbitmq-node1-1 rabbitmqctl list_queues name messages consumers
   ```
3. Mostrar en `:15672` los exchanges `pedido.notificacion`, `pedido.documento`, `ticket` y las 3 colas + 3 DLQ.
4. Forzar un fallo para la DLQ:
   ```powershell
   $body = @{
     dominio="NOTIFICACIONES"; tipo="pedido.creado"; pedidoId=9001
     cliente="Demo EFT"; email="demo@acme.com"; estado="RECIBIDO"
     total=15990; detalle="fallo controlado"; forzarDlq=$true
   } | ConvertTo-Json
   irm -Method Post -Uri http://localhost:8091/admin/eventos -Headers $H -ContentType "application/json" -Body $body
   ```
5. Refrescar Rabbit UI y mostrar `notificaciones.pedidos.dlq` con 1 mensaje.
6. Mostrar el admin REST (microservicio administrador de RabbitMQ):
   ```powershell
   irm http://localhost:8091/admin/queues -Headers $H
   irm http://localhost:8091/admin/dlq -Headers $H
   irm http://localhost:8091/admin/queues/notificaciones.pedidos/messages -Headers $H
   ```
- Frase: “3 reintentos, NACK sin requeue y el mensaje queda en la DLQ; no se pierde”.

### 3:00–5:00 · Kafka: publicación, consumo y DLT (B)
1. Abrir Kafka-ui `:8086`, cluster `pedidos360-local`, tópicos `pedidos360.pedido.eventos` y `pedidos360.pedido.auditoria`.
2. Publicar un evento normal por el admin:
   ```powershell
   $evt = @{
     topic="pedidos360.pedido.eventos"; key="9002"; tipo="pedido.creado"
     pedidoId=9002; cliente="Demo EFT"; email="demo@acme.com"
     estado="RECIBIDO"; total=15990; detalle="evento normal"
   } | ConvertTo-Json
   irm -Method Post -Uri http://localhost:8091/admin/kafka/eventos -Headers $H -ContentType "application/json" -Body $evt
   ```
3. Mostrar el mensaje en Kafka-ui (Topics → Messages) y el grupo `pedidos360-analitica`.
4. Publicar un evento que falla en el consumidor:
   ```powershell
   $evt["pedidoId"] = 9003
   $evt["key"] = "9003"
   $evt["detalle"] = "FORZAR_KAFKA_DLT"
   $evt = $evt | ConvertTo-Json
   irm -Method Post -Uri http://localhost:8091/admin/kafka/eventos -Headers $H -ContentType "application/json" -Body $evt
   ```
5. Mostrar el tópico `pedidos360.pedido.eventos.DLT` y explicar los 3 reintentos con backoff.
6. Mostrar grupos y lag:
   ```powershell
   irm http://localhost:8091/admin/kafka/topics -Headers $H
   irm http://localhost:8091/admin/kafka/groups -Headers $H
   docker exec pedidos360-kafka-1 kafka-consumer-groups --bootstrap-server localhost:9092 --describe --all-groups
   ```
- Frase: “Kafka no reemplaza a RabbitMQ: agrega analítica y auditoría con el mismo evento”.

### 5:00–5:45 · Microservicio administrador y cierre de toma (B)
- Mostrar los endpoints REST del admin con curl (Swagger del backend en `:8090/swagger-ui.html`).
- Explicar que un solo microservicio administra RabbitMQ (`AmqpAdmin`) y Kafka (`AdminClient`) con rol `PEDIDOS_ADMIN`.
- Cierre parcial: “Ahora mostramos el clúster Kafka 3+3 del EP6”.

---

## Toma 2 · Clúster Kafka 3 Zookeeper + 3 brokers (1:30)

### 5:45–6:15 · Cambio de entorno en cámara (B)
```powershell
docker compose stop
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml start
docker ps --filter "name=ep6-" --format "table {{.Names}}\t{{.Status}}"
```
- Rótulo en edición: “Por RAM (3,5 GiB) los clústeres se muestran en tomas separadas”.

### 6:15–7:15 · Kafka 3+3 y Kafka-ui (B)
1. Abrir `http://localhost:8087`, cluster `pedidos360-ep6`.
2. Mostrar **Brokers**: 3 brokers, 0 réplicas fuera de sincronía.
3. Mostrar **Topics**: ambos tópicos con 3 particiones y RF 3.
4. Terminal:
   ```powershell
   docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --describe --topic pedidos360.pedido.eventos
   docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --describe --topic pedidos360.pedido.auditoria
   ```
   Señalar `PartitionCount: 3`, `ReplicationFactor: 3` e `Isr: 1,2,3`.
5. Publicar y consumir en vivo con CLI:
   ```powershell
   "demo-eft" | docker exec -i ep6-kafka1 kafka-console-producer --bootstrap-server kafka1:29092 --topic pedidos360.pedido.eventos
   docker exec ep6-kafka1 kafka-console-consumer --bootstrap-server kafka1:29092 --topic pedidos360.pedido.eventos --from-beginning --max-messages 1 --timeout-ms 15000
   ```
- Frase: “Con RF 3 y min.insync.replicas 2 se tolera la caída de un broker sin perder datos”.

### 7:15–7:30 · Cierre (A y B)
- A: “Entregamos los repos de frontend y backend, los compose de RabbitMQ y Kafka 3+3, `.env.example` y READMEs”.
- B: “Todo quedó documentado y reproducible en Docker local. Gracias.”
- Mostrar en pantalla las URLs de los repos y el correo de entrega.

---

## Post-producción

1. Unir tomas con dos rótulos: “Toma 1 · stack base” y “Toma 2 · clúster Kafka 3+3”.
2. Verificar que se vean ambos integrantes y que la duración sea **≤ 8:00**.
3. Exportar 1080p, subir a YouTube (no listado) o Drive con permiso de lectura.
4. Pegar en AVA y en el correo:
   - URL repo frontend
   - URL repo backend
   - URL del video
5. Guardar una copia local del video y de la captura de pantalla de la entrega.

## Plan B si falla algo en vivo

- Login: mostrar la captura del dashboard y el token en Swagger; explicar el flujo.
- RabbitMQ: usar `rabbitmqctl list_queues` y la captura de la DLQ.
- Kafka: usar `kafka-topics --describe` y Kafka-ui; el lag se muestra por CLI.
- Si Docker no responde: reiniciar Docker Desktop y volver a intentar; no grabar reinicios largos.
