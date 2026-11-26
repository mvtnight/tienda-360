package com.pedidos360.admin.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Pattern;

/** Actualizacion de configuracion basica de un topico (retencion y cleanup). */
public record TopicConfigRequest(
        @Min(1) @Max(50) int partitions,
        @Min(1000) long retentionMs,
        @Pattern(regexp = "delete|compact|compact,delete") String cleanupPolicy) {
}
