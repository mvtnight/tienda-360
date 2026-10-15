# Evidencias Mensajeria RabbitMQ - 2026-10-15 20:29

Cluster: rabbit@rabbitmq-node1  (RabbitMQ 3.13.7)

## Nodos
- `rabbit@rabbitmq-node1` running=True tipo=disc
- `rabbit@rabbitmq-node2` running=True tipo=disc

## Colas
- `documentos.pedidos` msgs=0 ready=0 unacked=0 consumers=1
- `documentos.pedidos.dlq` msgs=0 ready=0 unacked=0 consumers=0
- `notificaciones.pedidos` msgs=0 ready=0 unacked=0 consumers=1
- `notificaciones.pedidos.dlq` msgs=0 ready=0 unacked=0 consumers=0
- `tickets.pedidos` msgs=0 ready=0 unacked=0 consumers=1
- `tickets.pedidos.dlq` msgs=0 ready=0 unacked=0 consumers=0

## Exchanges
- `pedido.documento` (topic)
- `pedido.documento.dlx` (direct)
- `pedido.notificacion` (direct)
- `pedido.notificacion.dlx` (direct)
- `ticket` (topic)
- `ticket.dlx` (direct)

## Publicacion de eventos
- notificaciones: pedido.notificacion [pedido.notificacion] routed=True
- documentos: pedido.documento [pedido.documento.generado] routed=True
- tickets: ticket [ticket.abierto] routed=True
