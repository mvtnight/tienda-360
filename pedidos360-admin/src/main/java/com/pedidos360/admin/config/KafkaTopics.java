package com.pedidos360.admin.config;

/**
 * Topologia Kafka del administrador (espejo del backend).
 *
 * <p>Ambos microservicios comparten los mismos nombres sin acoplarse por
 * codigo: el admin puede crear, inspeccionar y eliminar estos topicos.
 */
public final class KafkaTopics {

    private KafkaTopics() {
    }

    public static final String EVENTOS = "pedidos360.pedido.eventos";
    public static final String AUDITORIA = "pedidos360.pedido.auditoria";
    public static final String DLT_SUFFIX = ".DLT";

    public static final int EVENTOS_PARTICIONES = 3;
    public static final int AUDITORIA_PARTICIONES = 2;
    public static final int REPLICACION = 1;
    public static final long EVENTOS_RETENCION_MS = 7L * 24 * 60 * 60 * 1000;
    public static final long AUDITORIA_RETENCION_MS = 30L * 24 * 60 * 60 * 1000;

    public static final String CLEANUP_DELETE = "delete";
    public static final String CLEANUP_COMPACT = "compact";
}
