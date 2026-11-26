package com.pedidos360.backend.messaging.kafka;

import com.pedidos360.backend.config.KafkaTopics;
import com.pedidos360.backend.service.AuditoriaStreamService;
import com.pedidos360.backend.service.StreamAnaliticaService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

/**
 * Consumidores Kafka del backend.
 *
 * <p>La capa de mensajeria solo deserializa y delega en servicios de dominio;
 * los reintentos y el envio al DLT los configura {@code KafkaConfig}. Dos
 * consumer groups distintos permiten balanceo y procesamiento independiente
 * de cada flujo (analitica y auditoria).
 */
@Component
public class PedidoStreamListener {

    private static final Logger log = LoggerFactory.getLogger(PedidoStreamListener.class);

    private final StreamAnaliticaService analitica;
    private final AuditoriaStreamService auditoria;

    public PedidoStreamListener(StreamAnaliticaService analitica, AuditoriaStreamService auditoria) {
        this.analitica = analitica;
        this.auditoria = auditoria;
    }

    @KafkaListener(
            topics = KafkaTopics.EVENTOS,
            groupId = KafkaTopics.GROUP_ANALITICA,
            containerFactory = "kafkaListenerContainerFactory")
    public void consumirEventos(PedidoStreamEvento evento) {
        log.debug("[kafka] recibido en '{}' tipo={} pedidoId={}",
                KafkaTopics.EVENTOS, evento.tipo(), evento.pedidoId());
        analitica.procesar(evento);
    }

    @KafkaListener(
            topics = KafkaTopics.AUDITORIA,
            groupId = KafkaTopics.GROUP_AUDITORIA,
            containerFactory = "kafkaListenerContainerFactory")
    public void consumirAuditoria(PedidoStreamEvento evento) {
        log.debug("[kafka] recibido en '{}' pedidoId={} estado={}",
                KafkaTopics.AUDITORIA, evento.pedidoId(), evento.estado());
        auditoria.registrar(evento);
    }
}
