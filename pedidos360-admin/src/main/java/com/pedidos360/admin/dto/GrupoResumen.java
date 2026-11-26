package com.pedidos360.admin.dto;

/** Vista de un consumer group de Kafka. */
public record GrupoResumen(String groupId, String state, int members) {
}
