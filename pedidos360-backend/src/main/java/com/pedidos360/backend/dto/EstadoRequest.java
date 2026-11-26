package com.pedidos360.backend.dto;

import com.pedidos360.backend.model.EstadoPedido;
import io.swagger.v3.oas.annotations.media.Schema;
import jakarta.validation.constraints.NotNull;

@Schema(name = "EstadoRequest", description = "Nuevo estado del pedido")
public record EstadoRequest(
        @Schema(description = "Estado a aplicar", example = "ENVIADO")
        @NotNull EstadoPedido estado) {
}
