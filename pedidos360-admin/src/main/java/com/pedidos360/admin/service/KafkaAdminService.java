package com.pedidos360.admin.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.pedidos360.admin.dto.GrupoResumen;
import com.pedidos360.admin.dto.KafkaEventoRequest;
import com.pedidos360.admin.dto.PublicarKafkaResponse;
import com.pedidos360.admin.dto.TopicConfigRequest;
import com.pedidos360.admin.dto.TopicRequest;
import com.pedidos360.admin.dto.TopicResumen;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.AlterConfigOp;
import org.apache.kafka.clients.admin.Config;
import org.apache.kafka.clients.admin.ConfigEntry;
import org.apache.kafka.clients.admin.ConsumerGroupDescription;
import org.apache.kafka.clients.admin.NewPartitions;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.admin.TopicDescription;
import org.apache.kafka.common.TopicPartitionInfo;
import org.apache.kafka.common.config.ConfigResource;
import org.apache.kafka.common.config.TopicConfig;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.TimeUnit;

/**
 * Encapsula la administracion Kafka en {@link AdminClient}: crear, listar,
 * modificar y eliminar topicos, e inspeccionar consumer groups. El controlador
 * REST solo invoca estos metodos de alto nivel.
 */
@Service
public class KafkaAdminService {

    private static final Logger log = LoggerFactory.getLogger(KafkaAdminService.class);
    private static final Duration TIMEOUT = Duration.ofSeconds(10);

    private final AdminClient admin;
    private final KafkaTemplate<String, String> template;
    private final ObjectMapper objectMapper;

    public KafkaAdminService(AdminClient admin, KafkaTemplate<String, String> template,
            ObjectMapper objectMapper) {
        this.admin = admin;
        this.template = template;
        this.objectMapper = objectMapper;
    }

    public List<TopicResumen> listarTopics() {
        try {
            Set<String> nombres = admin.listTopics().names().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            List<TopicResumen> resultado = new ArrayList<>();
            for (String nombre : nombres.stream().sorted().toList()) {
                TopicDescription desc = admin.describeTopics(List.of(nombre))
                        .allTopicNames().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS).get(nombre);
                Config config = configuracionDe(nombre);
                int particiones = desc.partitions().size();
                short replicas = (short) desc.partitions().stream()
                        .mapToInt(p -> p.replicas().size()).max().orElse(1);
                resultado.add(new TopicResumen(
                        nombre,
                        particiones,
                        replicas,
                        valor(config, TopicConfig.RETENTION_MS_CONFIG, -1),
                        valor(config, TopicConfig.CLEANUP_POLICY_CONFIG, "-"),
                        nombre.startsWith("_")));
            }
            return resultado;
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new KafkaAdminException("Listado de topicos interrumpido", e);
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudieron listar los topicos: " + e.getMessage(), e);
        }
    }

    public TopicResumen obtenerTopic(String nombre) {
        return listarTopics().stream()
                .filter(t -> t.name().equals(nombre))
                .findFirst()
                .orElseThrow(() -> new KafkaAdminException("Topico no encontrado: " + nombre));
    }

    public void crearTopic(TopicRequest request) {
        Map<String, String> configs = new HashMap<>();
        configs.put(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(request.retentionMs()));
        configs.put(TopicConfig.CLEANUP_POLICY_CONFIG, request.cleanupPolicy());
        NewTopic topic = new NewTopic(request.name(), request.partitions(), request.replicationFactor())
                .configs(configs);
        try {
            admin.createTopics(List.of(topic)).all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            log.info("[kafka-admin] topico '{}' creado (particiones={}, replicas={}, retention={}, cleanup={})",
                    request.name(), request.partitions(), request.replicationFactor(),
                    request.retentionMs(), request.cleanupPolicy());
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo crear el topico '" + request.name() + "': " + e.getMessage(), e);
        }
    }

    /** Modifica configuracion y aumenta particiones de un topico existente. */
    public TopicResumen actualizarTopic(String nombre, TopicConfigRequest request) {
        try {
            TopicResumen actual = obtenerTopic(nombre);
            ConfigResource recurso = new ConfigResource(ConfigResource.Type.TOPIC, nombre);
            List<AlterConfigOp> cambios = List.of(
                    new AlterConfigOp(new ConfigEntry(TopicConfig.RETENTION_MS_CONFIG,
                            String.valueOf(request.retentionMs())), AlterConfigOp.OpType.SET),
                    new AlterConfigOp(new ConfigEntry(TopicConfig.CLEANUP_POLICY_CONFIG,
                            request.cleanupPolicy()), AlterConfigOp.OpType.SET));
            admin.incrementalAlterConfigs(Map.of(recurso, cambios))
                    .all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);

            if (request.partitions() > actual.partitions()) {
                admin.createPartitions(Map.of(nombre, NewPartitions.increaseTo(request.partitions())))
                        .all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            }
            log.info("[kafka-admin] topico '{}' actualizado (particiones={}, retention={}, cleanup={})",
                    nombre, Math.max(request.partitions(), actual.partitions()),
                    request.retentionMs(), request.cleanupPolicy());
            return obtenerTopic(nombre);
        } catch (KafkaAdminException e) {
            throw e;
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo actualizar el topico '" + nombre + "': " + e.getMessage(), e);
        }
    }

    public void eliminarTopic(String nombre) {
        try {
            admin.deleteTopics(List.of(nombre)).all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            log.info("[kafka-admin] topico '{}' eliminado", nombre);
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo eliminar el topico '" + nombre + "': " + e.getMessage(), e);
        }
    }

    public Map<String, String> configuracion(String nombre) {
        Config config = configuracionDe(nombre);
        Map<String, String> plano = new LinkedHashMap<>();
        config.entries().stream()
                .filter(e -> e.name().equals(TopicConfig.RETENTION_MS_CONFIG)
                        || e.name().equals(TopicConfig.CLEANUP_POLICY_CONFIG)
                        || e.name().equals(TopicConfig.MAX_MESSAGE_BYTES_CONFIG))
                .forEach(e -> plano.put(e.name(), e.value()));
        return plano;
    }

    public List<GrupoResumen> listarGrupos() {
        try {
            Collection<String> ids = admin.listConsumerGroups().all()
                    .get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS).stream()
                    .map(g -> g.groupId()).sorted().toList();
            if (ids.isEmpty()) {
                return List.of();
            }
            Map<String, ConsumerGroupDescription> desc = admin.describeConsumerGroups(ids)
                    .all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            return desc.values().stream()
                    .map(g -> new GrupoResumen(g.groupId(), g.state().name(), g.members().size()))
                    .sorted((a, b) -> a.groupId().compareTo(b.groupId()))
                    .toList();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new KafkaAdminException("Listado de grupos interrumpido", e);
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudieron listar los consumer groups: " + e.getMessage(), e);
        }
    }

    public GrupoResumen obtenerGrupo(String groupId) {
        try {
            ConsumerGroupDescription g = admin.describeConsumerGroups(List.of(groupId))
                    .all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS).get(groupId);
            if (g == null) {
                throw new KafkaAdminException("Consumer group no encontrado: " + groupId);
            }
            return new GrupoResumen(g.groupId(), g.state().name(), g.members().size());
        } catch (KafkaAdminException e) {
            throw e;
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo inspeccionar el grupo '" + groupId + "': " + e.getMessage(), e);
        }
    }

    /** Publica un evento de prueba respetando el DTO del consumidor del backend. */
    public PublicarKafkaResponse publicar(KafkaEventoRequest request) {
        Map<String, Object> payload = new HashMap<>();
        payload.put("tipo", request.tipo());
        payload.put("pedidoId", request.pedidoId());
        payload.put("cliente", request.cliente());
        payload.put("email", request.email());
        payload.put("estado", request.estado());
        payload.put("total", request.total());
        payload.put("ocurridoEn", Instant.now().toString());
        payload.put("detalle", request.detalle());
        try {
            String json = objectMapper.writeValueAsString(payload);
            String key = request.key() == null || request.key().isBlank()
                    ? String.valueOf(request.pedidoId()) : request.key();
            var resultado = template.send(request.topic(), key, json)
                    .get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS);
            log.info("[kafka-admin] evento '{}' publicado en '{}' partition={} offset={}",
                    request.tipo(), request.topic(),
                    resultado.getRecordMetadata().partition(), resultado.getRecordMetadata().offset());
            return new PublicarKafkaResponse(request.topic(), key,
                    resultado.getRecordMetadata().partition(),
                    resultado.getRecordMetadata().offset(), true);
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo publicar en '" + request.topic() + "': " + e.getMessage(), e);
        }
    }

    private Config configuracionDe(String nombre) {
        try {
            ConfigResource recurso = new ConfigResource(ConfigResource.Type.TOPIC, nombre);
            return admin.describeConfigs(List.of(recurso))
                    .all().get(TIMEOUT.toMillis(), TimeUnit.MILLISECONDS).get(recurso);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new KafkaAdminException("Consulta de configuracion interrumpida", e);
        } catch (Exception e) {
            throw new KafkaAdminException("No se pudo leer la configuracion de '" + nombre + "': " + e.getMessage(), e);
        }
    }

    private ConfigEntry entrada(Config config, String clave) {
        return config.entries().stream()
                .filter(e -> e.name().equals(clave))
                .findFirst().orElse(null);
    }

    private long valor(Config config, String clave, long defecto) {
        ConfigEntry entrada = entrada(config, clave);
        if (entrada == null || entrada.value() == null) {
            return defecto;
        }
        try {
            return Long.parseLong(entrada.value());
        } catch (NumberFormatException e) {
            return defecto;
        }
    }

    private String valor(Config config, String clave, String defecto) {
        ConfigEntry entrada = entrada(config, clave);
        return entrada == null || entrada.value() == null ? defecto : entrada.value();
    }

    /** Señal de error de gestion Kafka para mapearla a HTTP 503. */
    public static class KafkaAdminException extends RuntimeException {
        public KafkaAdminException(String mensaje) {
            super(mensaje);
        }

        public KafkaAdminException(String mensaje, Throwable causa) {
            super(mensaje, causa);
        }
    }
}
