package com.pedidos360.backend.dto;

import com.pedidos360.backend.model.EstadoPedido;
import io.swagger.v3.oas.annotations.media.Schema;

import java.math.BigDecimal;
import java.time.Instant;
import java.util.List;

@Schema(name = "PedidoResponse", description = "Pedido devuelto por la API")
public record PedidoResponse(
        @Schema(description = "ID del pedido", example = "1")
        Long id,

        @Schema(description = "Nombre del cliente", example = "Ana Gómez")
        String cliente,

        @Schema(description = "Email de contacto", example = "ana@acme.com")
        String email,

        @Schema(description = "Items del pedido", example = "[\"Laptop Pro 16\"]")
        List<String> items,

        @Schema(description = "Total del pedido", example = "1899.99")
        BigDecimal total,

        @Schema(description = "Estado actual", example = "RECIBIDO")
        EstadoPedido estado,

        @Schema(description = "Subject (oid) del usuario que creó el pedido")
        String creador,

        @Schema(description = "Fecha de creación (ISO-8601)", example = "2026-11-26T16:00:00Z")
        Instant createdAt) {
}
