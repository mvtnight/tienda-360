package com.pedidos360.admin.dto;

import com.pedidos360.admin.config.RabbitConfig;

/**
 * Dominios de mensajeria soportados y su enrutamiento.
 * Los nombres se toman de {@link RabbitConfig} (configuracion centralizada).
 */
public enum Dominio {
    NOTIFICACIONES(RabbitConfig.EX_NOTIFICACION, RabbitConfig.RK_NOTIFICACION, RabbitConfig.TIPO_DIRECT),
    DOCUMENTOS(RabbitConfig.EX_DOCUMENTO, RabbitConfig.RK_DOCUMENTO_GENERADO, RabbitConfig.TIPO_TOPIC),
    TICKETS(RabbitConfig.EX_TICKET, RabbitConfig.RK_TICKET_ABIERTO, RabbitConfig.TIPO_TOPIC);

    private final String exchange;
    private final String routingKey;
    private final String tipoExchange;

    Dominio(String exchange, String routingKey, String tipoExchange) {
        this.exchange = exchange;
        this.routingKey = routingKey;
        this.tipoExchange = tipoExchange;
    }

    public String exchange() { return exchange; }
    public String routingKey() { return routingKey; }
    public String tipoExchange() { return tipoExchange; }
}
