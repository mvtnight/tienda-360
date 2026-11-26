package com.pedidos360.backend.service;

import com.pedidos360.backend.messaging.kafka.PedidoStreamEvento;
import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validator;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Logica de negocio del flujo de analitica.
 *
 * <p>No conoce Kafka: recibe el DTO ya deserializado. Mantiene contadores por
 * tipo de evento para ilustrar el uso del stream (en un sistema real alimentaria
 * un store de metricas).
 */
@Service
public class StreamAnaliticaService {

    private static final Logger log = LoggerFactory.getLogger(StreamAnaliticaService.class);

    private final Validator validator;
    private final ConcurrentHashMap<String, AtomicLong> conteos = new ConcurrentHashMap<>();

    public StreamAnaliticaService(Validator validator) {
        this.validator = validator;
    }

    public void procesar(PedidoStreamEvento evento) {
        Set<ConstraintViolation<PedidoStreamEvento>> errores = validator.validate(evento);
        if (!errores.isEmpty()) {
            throw new IllegalArgumentException("Payload Kafka invalido: " + errores);
        }
        if (evento.esPruebaFallo()) {
            throw new IllegalStateException("Fallo simulado en analitica (FORZAR_KAFKA_DLT)");
        }
        long total = conteos.computeIfAbsent(evento.tipo(), k -> new AtomicLong()).incrementAndGet();
        log.info("[kafka-analitica] tipo={} pedidoId={} cliente={} total={} acumulado={}",
                evento.tipo(), evento.pedidoId(), evento.cliente(), evento.total(), total);
    }

    public long totalProcesado(String tipo) {
        AtomicLong c = conteos.get(tipo);
        return c == null ? 0 : c.get();
    }
}
