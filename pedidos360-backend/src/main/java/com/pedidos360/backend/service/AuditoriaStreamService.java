package com.pedidos360.backend.service;

import com.pedidos360.backend.messaging.kafka.PedidoStreamEvento;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.concurrent.ConcurrentHashMap;

/**
 * Logica del flujo de auditoria: conserva el ultimo estado conocido de cada
 * pedido. El topico de auditoria usa cleanup.policy=compact, por lo que Kafka
 * mantiene el ultimo valor por clave (pedidoId).
 */
@Service
public class AuditoriaStreamService {

    private static final Logger log = LoggerFactory.getLogger(AuditoriaStreamService.class);

    private final ConcurrentHashMap<Long, PedidoStreamEvento> ultimoEstado = new ConcurrentHashMap<>();

    public void registrar(PedidoStreamEvento evento) {
        if (evento.pedidoId() == null) {
            throw new IllegalArgumentException("pedidoId es obligatorio en auditoria");
        }
        if (evento.esPruebaFallo()) {
            throw new IllegalStateException("Fallo simulado en auditoria (FORZAR_KAFKA_DLT)");
        }
        PedidoStreamEvento anterior = ultimoEstado.put(evento.pedidoId(), evento);
        log.info("[kafka-auditoria] pedidoId={} estado={} anterior={} actual={}",
                evento.pedidoId(), evento.estado(),
                anterior == null ? "-" : anterior.estado(), evento.tipo());
    }

    public PedidoStreamEvento ultimoEstado(Long pedidoId) {
        return ultimoEstado.get(pedidoId);
    }
}
