package com.pedidos360.admin.dto;

/** Confirmacion de una publicacion en Kafka. */
public record PublicarKafkaResponse(
        String topic, String key, int partition, long offset, boolean enviado) {
}
