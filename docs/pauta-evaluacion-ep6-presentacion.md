# Evaluación Parcial N° 6 — Presentación (DSY1107)

> Pauta incorporada desde `pauta-evaluacion-ep6-presentacion.pdf`
> (origen: carpeta Descargas, `presentacion evaluacion.pdf`).
> Texto extraído del PDF; revisar el original para tablas exactas.

## Datos generales

| Campo | Valor |
|---|---|
| Sigla | **EFT / DSY1107** |
| Nombre asignatura | **Desarrollo Cloud Native I** |
| Evaluación | **Evaluación Parcial N° 6 (18%)** |
| Tipo de situación evaluativa | **Presentación 100%** |
| Individual/Grupal | Individual (presentación grupal respondiendo dudas; cada estudiante fundamenta su propuesta) |
| Tiempo asignado | 5 horas pedagógicas |
| Tiempo de desarrollo | 2 semanas para el encargo + presentación |
| Total | 100% |

## 1. Instrucciones generales

- Evalúa la **integración de sistemas de streaming y analítica**.
- Se observará el **uso correcto de tópicos**, la **publicación y consumo de eventos**, la **justificación del diseño**, y **cómo Kafka complementa la arquitectura existente sin afectar las integraciones previas con RabbitMQ**.
- El encargo corresponde al **código frontend y backend** del sistema, entregado vía **GitHub**.

### Elementos que debe incluir la presentación

- Mostrar en la **plataforma cloud** la **creación de la instancia de API Manager** en funcionamiento.
- Mostrar la **configuración de API Manager** que permite llamar a los endpoints del backend.
- Demostrar que el **frontend consume los endpoints a través de API Manager** correctamente configurado.
- Mostrar que el **API Manager valida JWT**, rechazando peticiones inválidas y aceptando las correctas.
- Mostrar la **creación del tenant en IDaaS** y la existencia de **usuarios registrados**.
- Demostrar que el **frontend utiliza OAuth 2.0 / OpenID Connect** para iniciar sesión y obtener un **JWT válido**.
- Mostrar en la nube que **backend y frontend están desplegados, activos e integrados**.
- Mostrar la existencia de **dos nodos RabbitMQ** configurados y su integración en **clúster**.
- Demostrar que existen **tres colas de mensajes con sus respectivas DLQ** funcionando.
- Mostrar los **exchanges de tipo direct y topic** correctamente configurados en RabbitMQ.
- Demostrar en la nube la **ejecución de docker-compose** levantando servicios de RabbitMQ o Kafka.
- Mostrar en **Kafka-ui la creación de dos tópicos con 3 particiones y 3 réplicas cada uno**.

### Aspectos formales

- Presentación entre **5 y 10 minutos**.
- **Orden e hilo conductor**, lenguaje técnico.
- Materiales del curso; computadores del taller TAITE 7.

## 2. Pauta de evaluación (100%)

### Niveles de logro

| Nivel | % |
|---|---|
| Muy buen desempeño | 100% |
| Buen desempeño | 80% |
| Desempeño aceptable | 60% |
| Desempeño incipiente | 30% |
| Desempeño no logrado | 0% |

### Indicadores

| # | Indicador | Ponderación |
|---|---|---|
| 1 | Explica la **arquitectura Kafka** con Docker Compose: rol de **tres Zookeeper**, **tres brokers**, soporte a **disponibilidad y tolerancia a fallos**. | **10%** |
| 2 | Justifica **dos tópicos con 3 particiones y 3 réplicas**, procesamiento distribuido y **resiliencia ante fallos / grandes volúmenes**. | **10%** |
| 3 | Muestra **Kafka UI** levantado con Docker Compose y administración de **brokers, tópicos, particiones y mensajes**. | **5%** |
| 4 | Explica **producción y consumo de eventos** desde tópicos definidos por microservicios, flujo completo y **justificación funcional/performance**. | **12%** |
| 5 | Describe **diseño de eventos**: estructura y **datos necesarios para resolver los casos de uso**. | **6%** |
| 6 | Muestra **reacción a nuevos eventos en tiempo real / cuasi real**: detectar cambios, actualizar estados o **disparar procesos automáticamente**. | **12%** |
| 7 | Explica **administración Kafka**: particiones, réplicas, retention, consumer groups, configuraciones para **rendimiento, disponibilidad, consistencia**. | **15%** |
| 8 | Supervisa vía **Kafka UI o CLI**: **offsets, lag, distribución de consumo**; anticipa/resuelve problemas operacionales. | **15%** |
| 9 | Define **casos de uso que requieren streaming**; topics, consumer groups y **retención ajustados por necesidad funcional**. | **15%** |
|   | **Total** | **100%** |

---

## Alineación con Pedidos360

Ver **`docs/rubrica-ep6-presentacion-dsy1107.md`** para la matriz completa con evidencia, nivel estimado y brechas.
