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

## Nota de estado

Compose escrito y revisado; **pendiente de verificación en vivo** porque el daemon de Docker Desktop
devolvía `500`/`UnknownHost` durante la prueba. Ver § "Recuperar Docker".

## Recuperar Docker Desktop

```powershell
Get-Process | Where-Object { $_.Name -match 'docker' } | Stop-Process -Force -ErrorAction SilentlyContinue
wsl.exe --shutdown
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
# esperar a que `docker ps` responda; luego:
docker compose -p pedidos360 -f docker-compose.yml up -d            # stack EP5
docker compose -p pedidos360-ep6 -f docker-compose.ep6.yml up -d     # clúster EP6
```
