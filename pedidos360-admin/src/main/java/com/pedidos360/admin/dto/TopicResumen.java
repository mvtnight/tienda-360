package com.pedidos360.admin.dto;

/** Vista resumida de un topico Kafka con sus parametros de administracion. */
public record TopicResumen(
        String name,
        int partitions,
        short replicationFactor,
        long retentionMs,
        String cleanupPolicy,
        boolean internal) {
}
