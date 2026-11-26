package com.pedidos360.backend.dto;

import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;
import java.util.List;

@Schema(name = "PedidoRequest", description = "Datos para crear un pedido")
public record PedidoRequest(
        @Schema(description = "Nombre del cliente", example = "Ana Gómez")
        @NotBlank String cliente,

        @Schema(description = "Email de contacto", example = "ana@acme.com")
        String email,

        @Schema(description = "Items del pedido (al menos uno)",
                example = "[\"Laptop Pro 16\", \"Teclado mecánico\"]")
        @NotEmpty List<@NotBlank String> items,

        @Schema(description = "Total del pedido (mayor a 0)", example = "1899.99")
        @NotNull @DecimalMin(value = "0.01") BigDecimal total) {
}
