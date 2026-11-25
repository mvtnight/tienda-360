package com.pedidos360.admin.config;

/**
 * Nombres de la topologia RabbitMQ para el microservicio administrador.
 *
 * <p>Se mantienen identicos a los declarados en {@code pedidos360-backend}
 * ({@code com.pedidos360.backend.config.RabbitConfig}) para que ambos
 * microservicios operen sobre la misma topologia sin valores sueltos.
 */
public final class RabbitConfig {

    private RabbitConfig() {
    }

    // ---- Dominio: notificaciones (Direct) ----
    public static final String EX_NOTIFICACION = "pedido.notificacion";
    public static final String EX_NOTIFICACION_DLX = EX_NOTIFICACION + ".dlx";
    public static final String Q_NOTIFICACION = "notificaciones.pedidos";
    public static final String Q_NOTIFICACION_DLQ = Q_NOTIFICACION + ".dlq";
    public static final String RK_NOTIFICACION = EX_NOTIFICACION;

    // ---- Dominio: documentos (Topic) ----
    public static final String EX_DOCUMENTO = "pedido.documento";
    public static final String EX_DOCUMENTO_DLX = EX_DOCUMENTO + ".dlx";
    public static final String Q_DOCUMENTO = "documentos.pedidos";
    public static final String Q_DOCUMENTO_DLQ = Q_DOCUMENTO + ".dlq";
    public static final String RK_DOCUMENTO_PREFIJO = EX_DOCUMENTO + ".";
    public static final String RK_DOCUMENTO = RK_DOCUMENTO_PREFIJO + "*";
    public static final String RK_DOCUMENTO_GENERADO = RK_DOCUMENTO_PREFIJO + "generado";

    // ---- Dominio: tickets (Topic) ----
    public static final String EX_TICKET = "ticket";
    public static final String EX_TICKET_DLX = EX_TICKET + ".dlx";
    public static final String Q_TICKET = "tickets.pedidos";
    public static final String Q_TICKET_DLQ = Q_TICKET + ".dlq";
    public static final String RK_TICKET_PREFIJO = EX_TICKET + ".";
    public static final String RK_TICKET = RK_TICKET_PREFIJO + "*";
    public static final String RK_TICKET_ABIERTO = RK_TICKET_PREFIJO + "abierto";
    public static final String RK_TICKET_CANCELACION = RK_TICKET_PREFIJO + "cancelacion";

    // ---- Tipos de exchange ----
    public static final String TIPO_DIRECT = "Direct";
    public static final String TIPO_TOPIC = "Topic";
}
