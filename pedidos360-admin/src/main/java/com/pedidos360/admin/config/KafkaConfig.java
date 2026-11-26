package com.pedidos360.admin.config;

import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.AdminClientConfig;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.common.config.TopicConfig;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.DefaultKafkaProducerFactory;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;

import java.util.HashMap;
import java.util.Map;

/**
 * Cliente de administracion Kafka: {@link AdminClient} para operar topicos y
 * consumer groups, y un productor para publicar eventos de prueba.
 */
@Configuration
public class KafkaConfig {

    @Value("${spring.kafka.bootstrap-servers:localhost:9092}")
    private String bootstrapServers;

    @Value("${app.kafka.admin-auto-create:true}")
    private boolean adminAutoCreate;

    @Bean(destroyMethod = "close")
    public AdminClient kafkaAdminClient() {
        return AdminClient.create(Map.of(
                AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers,
                AdminClientConfig.CLIENT_ID_CONFIG, "pedidos360-admin"));
    }

    @Bean
    public KafkaTemplate<String, String> kafkaStringTemplate() {
        Map<String, Object> props = new HashMap<>();
        props.put(org.apache.kafka.clients.producer.ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers);
        props.put(org.apache.kafka.clients.producer.ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        props.put(org.apache.kafka.clients.producer.ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class);
        props.put(org.apache.kafka.clients.producer.ProducerConfig.ACKS_CONFIG, "all");
        props.put(org.apache.kafka.clients.producer.ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);
        return new KafkaTemplate<>(new DefaultKafkaProducerFactory<>(props));
    }

    @Bean
    public KafkaAdmin kafkaAdmin() {
        KafkaAdmin admin = new KafkaAdmin(Map.of(
                AdminClientConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrapServers));
        admin.setFatalIfBrokerNotAvailable(false);
        admin.setAutoCreate(adminAutoCreate);
        return admin;
    }

    @Bean
    public NewTopic kafkaTopicEventos() {
        return TopicBuilder.name(KafkaTopics.EVENTOS)
                .partitions(KafkaTopics.EVENTOS_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.EVENTOS_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_DELETE)
                .build();
    }

    @Bean
    public NewTopic kafkaTopicAuditoria() {
        return TopicBuilder.name(KafkaTopics.AUDITORIA)
                .partitions(KafkaTopics.AUDITORIA_PARTICIONES)
                .replicas(KafkaTopics.REPLICACION)
                .config(TopicConfig.RETENTION_MS_CONFIG, String.valueOf(KafkaTopics.AUDITORIA_RETENCION_MS))
                .config(TopicConfig.CLEANUP_POLICY_CONFIG, KafkaTopics.CLEANUP_COMPACT)
                .build();
    }
}
