# Evidencias Kafka - 2026-11-26 11:46

Broker: `localhost:9092` (contenedor `pedidos360-kafka-1`, Docker Compose).
RabbitMQ sigue siendo la mensajeria transaccional; Kafka agrega el stream de
analitica y auditoria sin modificar la integracion previa.

## Topicos (particiones / replicas / retencion / cleanup)
- `pedidos360.pedido.eventos` particiones=3 RF=1 retention=604800000ms cleanup=delete
- `pedidos360.pedido.auditoria` particiones=2 RF=1 retention=2592000000ms cleanup=compact
- `pedidos360.pedido.eventos.DLT` particiones=1 RF=1 retention=604800000ms cleanup=delete
- `pedidos360.pedido.auditoria.DLT` particiones=1 RF=1 retention=604800000ms cleanup=delete

## Consumer groups
- `pedidos360-analitica` state=Stable members=2
- `pedidos360-auditoria` state=Stable members=2

## Publicacion de eventos (DTO tipado, clave = pedidoId)
- pedidos360.pedido.eventos [pedido.creado] key=88114621 pedidoId=88114621
- pedidos360.pedido.auditoria [pedido.estado] key=99114621 pedidoId=99114621

## Consumo real (@KafkaListener -> servicios de dominio)
- StreamAnaliticaService pedidoId=88114621 procesado=True :: 2026-11-26T14:46:23.046Z  INFO 1 --- [pedidos360-backend] [ntainer#0-1-C-1] c.p.b.service.StreamAnaliticaService     : [kafka-analitica] tipo=pedido.creado pedidoId=88114621 cliente=Evidencia Kafka total=15000 acumulado=3
- AuditoriaStreamService pedidoId=99114621 procesado=True :: 2026-11-26T14:46:24.974Z  INFO 1 --- [pedidos360-backend] [ntainer#1-1-C-1] c.p.b.service.AuditoriaStreamService     : [kafka-auditoria] pedidoId=99114621 estado=DESPACHADO anterior=- actual=pedido.estado

## Errores / reintentos / DLT
- topico=pedidos360.pedido.eventos.DLT offset 2 -> 3 ok=True
- payload: {"tipo":"pedido.cancelado","pedidoId":77114621,"cliente":"Evidencia DLT","email":"dlt@acme.com","estado":"CANCELADO","total":999.99,"ocurridoEn":1795704381.401136300,"detalle":"FORZAR_KAFKA_DLT - evidencias-kafka.ps1"}

## Endpoints HTTP
- http://localhost:4200/ -> 200
- http://localhost:8085/bff/pedidos -> 401
- http://localhost:8090/health -> 200
- http://localhost:8091/health -> 200
- http://localhost:8086/ -> 200

Reproducible con: `powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1`
