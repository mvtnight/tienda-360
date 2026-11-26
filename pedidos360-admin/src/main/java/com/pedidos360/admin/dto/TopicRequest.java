package com.pedidos360.admin.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

/** Solicitud de creacion de topico Kafka con sus parametros de administracion. */
public record TopicRequest(
        @NotBlank @Pattern(regexp = "^[a-zA-Z0-9._-]+$") String name,
        @Min(1) @Max(50) int partitions,
        @Min(1) @Max(3) short replicationFactor,
        @Min(1000) long retentionMs,
        @Pattern(regexp = "delete|compact|compact,delete") String cleanupPolicy) {
}
