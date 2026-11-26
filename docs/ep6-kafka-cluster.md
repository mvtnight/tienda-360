# EP6 · Clúster Kafka local 3 Zookeeper + 3 brokers

Complementa el stack EP5 (`docker-compose.yml`, single-node Kafka) **sin tocarlo**.
Todo es **Docker local**; no se reactiva nada en la nube.

## Qué levanta `docker-compose.ep6.yml`

Proyecto compose separado `pedidos360-ep6`, red `kafka-cluster`:

- **3 Zookeeper** (`zoo1/2/3`, `cp-zookeeper:7.6.1`, ensemble `;`-separado, `ZOOKEEPER_SERVER_ID`, puertos host `12181/22181/32181`).
- **3 brokers Kafka** (`kafka1/2/3`, `cp-kafka:7.6.1`, `KAFKA_BROKER_ID=1/2/3`):
  - `KAFKA_ZOOKEEPER_CONNECT=zoo1:2181,zoo2:2181,zoo3:2181`
  - `KAFKA_LISTENERS=PLAINTEXT://0.0.0.0:29092,PLAINTEXT_HOST://0.0.0.0:9092`
  - inter-broker `kafkaN:29092`; host `localhost:19092/19094/19096` (no choca con EP5 `:9092`).
  - `KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR=3`, `KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR=3`, `KAFKA_TRANSACTION_STATE_LOG_MIN_ISR=2`
  - `KAFKA_DEFAULT_REPLICATION_FACTOR=3`, `KAFKA_MIN_INSYNC_REPLICAS=2`, `KAFKA_NUM_PARTITIONS=3`, `KAFKA_AUTO_CREATE_TOPICS_ENABLE=false`
- **Kafka-ui** `provectuslabs/kafka-ui`, `http://localhost:8087` (bootstrap `kafka1:29092,kafka2:29092,kafka3:29092`).

> Nota: puertos ajustados porque EP5 ya usa `:9092`, `:2181`, `:8086`.
> Separador de `ZOOKEEPER_SERVERS` para `cp-zookeeper:7.6.1` es **`;`**, no `,`.

## Tópicos EP6 (pauta: 2 + 3 particiones + 3 réplicas)

```powershell
docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --create --if-not-exists `
  --topic pedidos360.pedido.eventos --partitions 3 --replication-factor 3 `
  --config retention.ms=604800000 --config cleanup.policy=delete

docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --create --if-not-exists `
  --topic pedidos360.pedido.auditoria --partitions 3 --replication-factor 3 `
  --config retention.ms=2592000000 --config cleanup.policy=compact

# DLT (1 particion + 3 replicas)
docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --create --if-not-exists `
  --topic pedidos360.pedido.eventos.DLT --partitions 1 --replication-factor 3
docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --create --if-not-exists `
  --topic pedidos360.pedido.auditoria.DLT --partitions 1 --replication-factor 3
```

## Verificación

```powershell
docker exec ep6-kafka1 kafka-topics --bootstrap-server kafka1:29092 --describe --topic pedidos360.pedido.eventos
# esperar: 3 particiones; Replicas:[1,2,3]; Isr:[1,2,3] (o similar)
docker exec ep6-kafka1 kafka-consumer-groups --bootstrap-server kafka1:29092 --all-groups --describe
# kafka-ui -> http://localhost:8087
```

## Levantar

```powershell
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d
```

## Relación con la pauta EP6

Cubre el indicador **(1)** *arquitectura Kafka + 3 Zookeeper + 3 brokers + disponibilidad/tolerancia* y
**(2)** *2 tópicos con 3 particiones + 3 réplicas* y **(3)** *Kafka-ui*.
Para Pedidos360 (EP5 local single-node 3+2 + réplica 1) ver `docs/rubrica-ep6-presentacion-dsy1107.md`.

## Estado: VERIFICADO (evidencia real)

Clúster levantado y validado. Evidencia en `docs/evidencias/kafka-ep6/`:

- `topics-describe.txt` → ambos tópicos `PartitionCount: 3`, `ReplicationFactor: 3`,
  `Isr: 1,2,3` / `2,1,3` / `3,2,1`, `min.insync.replicas=2`; DLT `1 partición / RF 3`.
- `brokers.txt` → 3 brokers registrados (`kafka1/2/3:29092`, ids 1/2/3).
- `lag.txt` → grupo `ep6-verificacion` con **LAG real 1 + 1 + 0** (3 producidos, 1 consumido).
- `kafka-ui-topics.png` / `kafka-ui-brokers.png` → Kafka-ui `:8087` con 3 particiones, RF 3,
  **0 réplicas fuera de sincronía**.
- `docker-ps.txt` → 3 Zookeeper + 3 brokers + Kafka-ui `Up`.

Reproducir: `powershell -NoProfile -ExecutionPolicy Bypass -File .\infra\scripts\evidencias-kafka-ep6.ps1`
(el script solo levanta EP6; EP5 se asume arriba).

## Recursos (importante en este equipo)

El motor Docker tiene **~3,5 GiB** (host de 7,4 GB). Los brokers JVM por defecto piden ~1 GiB c/u → **OOM
(`Exited 137`)** al sumar EP5 + EP6. Por eso el compose EP6 fija:

- brokers `KAFKA_HEAP_OPTS=-Xmx512m -Xms256m`
- Zookeeper `KAFKA_HEAP_OPTS=-Xmx256m -Xms128m`
- Kafka-ui `JAVA_OPTS=-Xmx256m -Xms128m`

Aun así, **EP5 y EP6 no caben a la vez**: correr **uno a la vez**
(`docker compose -p pedidos360 stop` antes de EP6 y viceversa). Con más RAM asignada a Docker
(Settings → Resources) se pueden tener ambos.

## Recuperar Docker Desktop

```powershell
Get-Process | Where-Object { $_.Name -match 'docker' } | Stop-Process -Force -ErrorAction SilentlyContinue
wsl.exe --shutdown
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
# esperar a que `docker ps` responda; luego:
docker compose -p pedidos360 -f docker-compose.yml up -d            # stack EP5
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d     # clúster EP6
```

Si el motor devuelve `500` en `/v1.51/...`: `docker desktop restart` (suele recuperarlo en ~1 min).
