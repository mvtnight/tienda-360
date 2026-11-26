package com.pedidos360.backend.messaging.kafka;

import com.pedidos360.backend.config.KafkaTopics;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

import java.util.Set;

/**
 * Productor Kafka de Pedidos360.
 *
 * <p>Publica el mismo evento de negocio en dos flujos: el stream de analitica
 * ({@link KafkaTopics#EVENTOS}) y el snapshot de auditoria
 * ({@link KafkaTopics#AUDITORIA}). La clave siempre es el pedidoId, de modo
 * que los eventos de un pedido se procesan en orden dentro de su particion.
 */
@Service
public class EventoKafkaPublisher {

    private static final Logger log = LoggerFactory.getLogger(EventoKafkaPublisher.class);

    private final KafkaTemplate<String, PedidoStreamEvento> template;
    private final Validator validator;
    private final boolean enabled;

    public EventoKafkaPublisher(KafkaTemplate<String, PedidoStreamEvento> template,
            Validator validator,
            @Value("${app.kafka.enabled:true}") boolean enabled) {
        this.template = template;
        this.validator = validator;
        this.enabled = enabled;
    }

    public void publicar(PedidoStreamEvento evento) {
        if (!enabled) {
            log.debug("[kafka] publicacion desactivada (app.kafka.enabled=false)");
            return;
        }
        Set<ConstraintViolation<PedidoStreamEvento>> errores = validator.validate(evento);
        if (!errores.isEmpty()) {
            log.warn("[kafka] evento rechazado por validacion: {}", errores);
            return;
        }
        publicarEn(KafkaTopics.EVENTOS, evento);
        publicarEn(KafkaTopics.AUDITORIA, evento);
    }

    private void publicarEn(String topico, PedidoStreamEvento evento) {
        String key = String.valueOf(evento.pedidoId());
        try {
            template.send(topico, key, evento)
                    .whenComplete((result, ex) -> {
                        if (ex == null) {
                            log.info("[kafka] publicado en '{}' partition={} offset={} key={} tipo={}",
                                    topico, result.getRecordMetadata().partition(),
                                    result.getRecordMetadata().offset(), key, evento.tipo());
                        } else {
                            log.warn("[kafka] fallo al publicar en '{}': {}", topico, ex.getMessage());
                        }
                    });
        } catch (Exception ex) {
            log.warn("[kafka] no se pudo publicar '{}' en '{}': {}", evento.tipo(), topico, ex.getMessage());
        }
    }
}
