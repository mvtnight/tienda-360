package com.pedidos360.admin.web;

import com.pedidos360.admin.dto.GrupoResumen;
import com.pedidos360.admin.dto.KafkaEventoRequest;
import com.pedidos360.admin.dto.PublicarKafkaResponse;
import com.pedidos360.admin.dto.TopicConfigRequest;
import com.pedidos360.admin.dto.TopicRequest;
import com.pedidos360.admin.dto.TopicResumen;
import com.pedidos360.admin.service.KafkaAdminService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Map;

/**
 * Administracion de la plataforma Kafka: topicos, configuraciones y consumer
 * groups. Toda la gestion se delega en {@link KafkaAdminService}.
 */
@RestController
@RequestMapping("/admin/kafka")
@Validated
@PreAuthorize("hasRole('PEDIDOS_ADMIN')")
public class KafkaAdminController {

    private final KafkaAdminService service;

    public KafkaAdminController(KafkaAdminService service) {
        this.service = service;
    }

    @GetMapping("/topics")
    public List<TopicResumen> topics() {
        return service.listarTopics();
    }

    @GetMapping("/topics/{nombre}")
    public TopicResumen topic(@PathVariable String nombre) {
        return service.obtenerTopic(nombre);
    }

    @GetMapping("/topics/{nombre}/config")
    public Map<String, String> configuracion(@PathVariable String nombre) {
        return service.configuracion(nombre);
    }

    @PostMapping("/topics")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, String> crearTopic(@Valid @RequestBody TopicRequest request) {
        service.crearTopic(request);
        return Map.of("resultado", "Topico '" + request.name() + "' creado exitosamente");
    }

    @PutMapping("/topics/{nombre}")
    public TopicResumen actualizarTopic(@PathVariable String nombre,
            @Valid @RequestBody TopicConfigRequest request) {
        return service.actualizarTopic(nombre, request);
    }

    @DeleteMapping("/topics/{nombre}")
    public Map<String, String> eliminarTopic(@PathVariable String nombre) {
        service.eliminarTopic(nombre);
        return Map.of("resultado", "Topico '" + nombre + "' eliminado exitosamente");
    }

    @GetMapping("/groups")
    public List<GrupoResumen> grupos() {
        return service.listarGrupos();
    }

    @GetMapping("/groups/{groupId}")
    public GrupoResumen grupo(@PathVariable String groupId) {
        return service.obtenerGrupo(groupId);
    }

    @PostMapping("/eventos")
    @ResponseStatus(HttpStatus.CREATED)
    public PublicarKafkaResponse publicar(@Valid @RequestBody KafkaEventoRequest request) {
        return service.publicar(request);
    }
}
