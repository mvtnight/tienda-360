# EP6 · Evidencia Kafka clúster 3 + 3

- Fecha: 2026-11-26 (captura real)
- Compose: `docker-compose.ep6.yml` (proyecto `pedidos360-ep6`)
- Zookeeper: **3** (`zoo1/2/3`, ensemble con quorum)
- Brokers: **3** (`kafka1/2/3`, ids 1/2/3) · Kafka-ui: <http://localhost:8087>
- Tópicos: `pedidos360.pedido.eventos` (**3 particiones / RF 3**, `delete` 7 d) ·
  `pedidos360.pedido.auditoria` (**3 particiones / RF 3**, `compact` 30 d) ·
  `*.DLT` (**1 partición / RF 3**) · `min.insync.replicas=2`
- ISR verificado: `Isr: 1,2,3` / `2,1,3` / `3,2,1` en las 3 particiones de ambos tópicos
- Lag real: grupo `ep6-verificacion` → offsets 1/0/0 vs log-end 2/1/0 → **LAG 1 + 1 + 0**
- Kafka-ui: 3 brokers, 0 réplicas fuera de sincronía, 3 mensajes en `eventos`

## Archivos

| Archivo | Contenido |
|---|---|
| `docker-ps.txt` | 3 Zookeeper + 3 brokers + Kafka-ui `Up` |
| `brokers.txt` | 3 brokers registrados y APIs soportadas |
| `topics-describe.txt` | particiones, réplicas e ISR por tópico |
| `consumer-groups.txt` | offsets/lag del grupo `ep6-verificacion` |
| `lag.txt` | detalle CURRENT-OFFSET / LOG-END-OFFSET / LAG |
| `produce-consume.txt` | 3 mensajes publicados, 1 consumido |
| `kafka-ui-topics.png` | Kafka-ui: tópicos 3/3 y 0 réplicas fuera de sincronía |
| `kafka-ui-brokers.png` | Kafka-ui: vista de brokers |

## Reproducir

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\infra\scripts\evidencias-kafka-ep6.ps1
```

## Referencias

- Pauta: `docs/pauta-evaluacion-ep6-presentacion.md`
- Matriz: `docs/rubrica-ep6-presentacion-dsy1107.md`
- Cómo levantar: `docs/ep6-kafka-cluster.md`

> Nota de recursos: el motor Docker de este equipo tiene ~3,5 GiB. EP5 y EP6 **no caben a la vez**;
> la evidencia se capturó con EP6 arriba y luego se restauró EP5. Ver `docs/ep6-kafka-cluster.md`.
