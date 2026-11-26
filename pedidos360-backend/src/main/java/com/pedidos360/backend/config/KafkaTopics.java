package com.pedidos360.backend.config;

/**
 * Topologia Kafka de Pedidos360 (streaming / analitica).
 *
 * <p>Se mantiene separada de RabbitMQ: RabbitMQ sigue resolviendo la mensajeria
 * transaccional de dominio y Kafka agrega el flujo de analitica sin alterar las
 * integraciones previas. Todos los nombres, particiones, replicacion y policies
 * viven aqui (cero literales sueltos en productores o consumidores).
 */
public final class KafkaTopics {

    private KafkaTopics() {
    }

    /** Eventos de negocio de pedidos, particionados por pedidoId. */
    public static final String EVENTOS = "pedidos360.pedido.eventos";
    /** Snapshot de auditoria/estado por pedido (compact). */
    public static final String AUDITORIA = "pedidos360.pedido.auditoria";
    /** Sufijo de los topicos de mensajes fallidos (DLT de Kafka). */
    public static final String DLT_SUFFIX = ".DLT";

    public static final String EVENTOS_DLT = EVENTOS + DLT_SUFFIX;
    public static final String AUDITORIA_DLT = AUDITORIA + DLT_SUFFIX;

    /** Consumer groups: un grupo por responsabilidad (balanceo y resiliencia). */
    public static final String GROUP_ANALITICA = "pedidos360-analitica";
    public static final String GROUP_AUDITORIA = "pedidos360-auditoria";

    /** Particiones y factor de replicacion (1 broker en el compose local). */
    public static final int EVENTOS_PARTICIONES = 3;
    public static final int AUDITORIA_PARTICIONES = 2;
    public static final int DLT_PARTICIONES = 1;
    public static final int REPLICACION = 1;

    /** Retencion en milisegundos. */
    public static final long EVENTOS_RETENCION_MS = 7L * 24 * 60 * 60 * 1000;   // 7 dias
    public static final long AUDITORIA_RETENCION_MS = 30L * 24 * 60 * 60 * 1000; // 30 dias
    public static final long DLT_RETENCION_MS = 7L * 24 * 60 * 60 * 1000;       // 7 dias

    /** Cleanup policy: delete para eventos, compact para ultimo estado por pedido. */
    public static final String CLEANUP_DELETE = "delete";
    public static final String CLEANUP_COMPACT = "compact";

    /** Tipos de evento transportados en el payload. */
    public static final String EVT_CREADO = "pedido.creado";
    public static final String EVT_ESTADO = "pedido.estado";
    public static final String EVT_CANCELADO = "pedido.cancelado";

    /** Marca para forzar un fallo en el consumidor y demostrar el DLT. */
    public static final String FORZAR_DLT = "FORZAR_KAFKA_DLT";
}
