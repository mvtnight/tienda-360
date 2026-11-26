package com.pedidos360.admin.dto;

import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;

/**
 * Evento publicado desde el admin. El JSON resultante respeta el contrato del
 * DTO del backend, por lo que los consumidores pueden leerlo sin cambios.
 */
public record KafkaEventoRequest(
        @NotBlank String topic,
        String key,
        @NotBlank String tipo,
        @NotNull Long pedidoId,
        String cliente,
        String email,
        String estado,
        @DecimalMin("0") BigDecimal total,
        String detalle) {
}
