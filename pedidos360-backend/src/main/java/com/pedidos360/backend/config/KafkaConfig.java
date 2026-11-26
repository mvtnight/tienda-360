package com.pedidos360.backend.config;

import com.pedidos360.backend.messaging.kafka.PedidoStreamEvento;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.common.config.TopicConfig;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.annotation.EnableKafka;
import org.springframework.kafka.config.ConcurrentKafkaListenerContainerFactory;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.ConsumerFactory;
import org.springframework.kafka.core.DefaultKafkaConsumerFactory;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.core.ProducerFactory;
import org.springframework.kafka.listener.ContainerProperties;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.kafka.support.serializer.JsonDeserializer;
import org.springframework.kafka.support.serializer.JsonSerializer;
import org.springframework.util.backoff.FixedBackOff;

import java.util.HashMap;
import java.util.Map;

/**
 * Cliente Kafka del backend: productor, consumidor, error handler con DLT y
 * declaracion de los topicos con particiones, replicacion y retention/cleanup.
 *
 * <p>Kafka complementa a RabbitMQ: RabbitMQ entrega los comandos de dominio y
 * Kafka alimenta el stream de analitica. Ninguna integracion previa se modifica.
 */
@Configuration
@EnableKafka
public class KafkaConfig {

    @Value("${spring.kafka.bootstrap-servers:localhost:9092}")
    private String bootstrapServers;

    @Value("${app.kafka.listener-auto-startup:true}")
    private boolean listenerAutoStartup;

    @Value("${app.kafka.admin-auto-create:true}")
    private boolean adminAutoCreate;

    /** Productor tipado: clave String (pedidoId) y valor JSON del DTO. */
    @Bean
    public ProducerFactory<String, PedidoStreamEvento> kafkaProducerFactory() {
        Map<String, Object> props = new HashMap<>();
        props.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers);
        props.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        props.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, JsonSerializer.class);
        props.put(ProducerConfig.ACKS_CONFIG, "all");
        props.put(ProducerConfig.RETRIES_CONFIG, 3);
        props.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);
        props.put(ProducerConfig.COMPRESSION_TYPE_CONFIG, "gzip");
        props.put(ProducerConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, 5);
        return new DefaultKafkaProducerFactory<>(props);
    }

    @Bean
    public KafkaTemplate<String, PedidoStreamEvento> kafkaTemplate(
            ProducerFactory<String, PedidoStreamEvento> factory) {
        return new KafkaTemplate<>(factory);
    }

    /** Consumidor JSON tipado, sin depender de type headers. */
    @Bean
    public ConsumerFactory<String, PedidoStreamEvento> kafkaConsumerFactory() {
        Map<String, Object> props = new HashMap<>();
        props.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers);
        props.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class);
        props.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, JsonDeserializer.class);
        props.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        props.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, false);
        props.put(ConsumerConfig.MAX_POLL_RECORDS_CONFIG, 20);
        props.put(JsonDeserializer.TRUSTED_PACKAGES, "com.pedidos360.backend.messaging.kafka");
        props.put(JsonDeserializer.USE_TYPE_INFO_HEADERS, false);
        props.put(JsonDeserializer.VALUE_DEFAULT_TYPE, PedidoStreamEvento.class.getName());
        return new DefaultKafkaConsumerFactory<>(props);
    }

    /**
     * Fabrica de listeners: ACK por registro, 2 hilos por grupo (balanceo de
     * carga entre particiones) y reintentos con dead-letter topic.
     */
    @Bean
    public ConcurrentKafkaListenerContainerFactory<String, PedidoStreamEvento> kafkaListenerContainerFactory(
            ConsumerFactory<String, PedidoStreamEvento> consumerFactory,
            KafkaTemplate<String, PedidoStreamEvento> template) {
        var factory = new ConcurrentKafkaListenerContainerFactory<String, PedidoStreamEvento>();
        factory.setConsumerFactory(consumerFactory);
        factory.setConcurrency(2);
        factory.setAutoStartup(listenerAutoStartup);

        ContainerProperties container = factory.getContainerProperties();
        container.setAckMode(ContainerProperties.AckMode.RECORD);

        // Los DLT tienen 1 particion: no se puede reutilizar el numero de
        // particion del topico origen (0..2 en eventos). Se publica en la 0.
        var recoverer = new org.springframework.kafka.listener.DeadLetterPublishingRecoverer(
                template,
                (record, exception) -> new org.apache.kafka.common.TopicPartition(
                        record.topic() + KafkaTopics.DLT_SUFFIX, 0));
        factory.setCommonErrorHandler(
                new DefaultErrorHandler(recoverer, new FixedBackOff(1000L, 3)));
        return factory;
    }

    /** Admin de topicos: declara la topologia al arrancar si el broker responde. */
    @Bean
    public KafkaAdmin kafkaAdmin() {
        KafkaAdmin admin = new KafkaAdmin(Map.of(
                org.apache.kafka.clients.admin.AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers));
        admin.setFatalIfBrokerNotAvailable(false);
        admin.setAutoCreate(adminAutoCreate);
        return admin;
    }

    @Bean
    public NewTopic topicEventos() {
        return TopicBuilder.name(KafkaTopics.EVENTOS)
                .partitions(KafkaTopics.EVENTOS_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.EVENTOS_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_DELETE)
                .build();
    }

    @Bean
    public NewTopic topicAuditoria() {
        return TopicBuilder.name(KafkaTopics.AUDITORIA)
                .partitions(KafkaTopics.AUDITORIA_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.AUDITORIA_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_COMPACT)
                .build();
    }

    @Bean
    public NewTopic topicEventosDlt() {
        return TopicBuilder.name(KafkaTopics.EVENTOS_DLT)
                .partitions(KafkaTopics.DLT_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.DLT_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_DELETE)
                .build();
    }

    @Bean
    public NewTopic topicAuditoriaDlt() {
        return TopicBuilder.name(KafkaTopics.AUDITORIA_DLT)
                .partitions(KafkaTopics.DLT_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.DLT_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_DELETE)
                .build();
    }
}
