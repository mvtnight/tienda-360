package com.pedidos360.backend.messaging.kafka;

import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;
import java.time.Instant;

/**
 * DTO tipado de los eventos publicados en los topicos Kafka.
 *
 * <p>Se usa tanto en el productor como en el consumidor, por lo que el contrato
 * del stream queda explicito y validable (Bean Validation).
 */
public record PedidoStreamEvento(
        @NotBlank String tipo,
        @NotNull Long pedidoId,
        @NotBlank String cliente,
        String email,
        String estado,
        @DecimalMin("0") BigDecimal total,
        Instant ocurridoEn,
        String detalle) {

    @JsonCreator
    public PedidoStreamEvento(
            @JsonProperty("tipo") String tipo,
            @JsonProperty("pedidoId") Long pedidoId,
            @JsonProperty("cliente") String cliente,
            @JsonProperty("email") String email,
            @JsonProperty("estado") String estado,
            @JsonProperty("total") BigDecimal total,
            @JsonProperty("ocurridoEn") Instant ocurridoEn,
            @JsonProperty("detalle") String detalle) {
        this.tipo = tipo;
        this.pedidoId = pedidoId;
        this.cliente = cliente;
        this.email = email;
        this.estado = estado;
        this.total = total;
        this.ocurridoEn = ocurridoEn == null ? Instant.now() : ocurridoEn;
        this.detalle = detalle;
    }

    public static PedidoStreamEvento de(String tipo, Long pedidoId, String cliente,
            String email, String estado, BigDecimal total, String detalle) {
        return new PedidoStreamEvento(tipo, pedidoId, cliente, email, estado,
                total, Instant.now(), detalle);
    }

    /** Marca utilizada por la demo para forzar el envio a un DLT. */
    public boolean esPruebaFallo() {
        return detalle != null && detalle.contains(com.pedidos360.backend.config.KafkaTopics.FORZAR_DLT);
    }
}
