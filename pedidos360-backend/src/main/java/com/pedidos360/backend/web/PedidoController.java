package com.pedidos360.backend.web;

import com.pedidos360.backend.dto.EstadoRequest;
import com.pedidos360.backend.dto.PedidoRequest;
import com.pedidos360.backend.dto.PedidoResponse;
import com.pedidos360.backend.service.PedidoService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.responses.ApiResponses;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestBody;

import java.util.List;

@Tag(name = "Pedidos", description = "Operaciones sobre pedidos. Todas requieren un JWT válido de Azure AD.")
@SecurityRequirement(name = "bearerAuth")
@RestController
@RequestMapping("/api/pedidos")
public class PedidoController {

    private final PedidoService service;

    public PedidoController(PedidoService service) {
        this.service = service;
    }

    @Operation(summary = "Listar pedidos",
            description = "Devuelve todos los pedidos. Requiere estar autenticado (cualquier rol).")
    @ApiResponses({
            @ApiResponse(responseCode = "200", description = "Listado de pedidos"),
            @ApiResponse(responseCode = "401", description = "Token ausente o inválido")
    })
    @GetMapping
    @PreAuthorize("isAuthenticated()")
    public List<PedidoResponse> listar() {
        return service.listar();
    }

    @Operation(summary = "Obtener un pedido por id",
            description = "Devuelve el detalle de un pedido. Requiere estar autenticado.")
    @ApiResponses({
            @ApiResponse(responseCode = "200", description = "Pedido encontrado"),
            @ApiResponse(responseCode = "404", description = "Pedido inexistente"),
            @ApiResponse(responseCode = "401", description = "Token ausente o inválido")
    })
    @GetMapping("/{id}")
    @PreAuthorize("isAuthenticated()")
    public ResponseEntity<PedidoResponse> obtener(
            @Parameter(description = "ID del pedido", example = "1") @PathVariable Long id) {
        PedidoResponse pedido = service.obtenerPorId(id);
        return pedido != null ? ResponseEntity.ok(pedido) : ResponseEntity.notFound().build();
    }

    @Operation(summary = "Crear pedido",
            description = "Crea un pedido y publica los eventos de creación en RabbitMQ y Kafka. "
                    + "Requiere rol PEDIDOS_ADMIN o PEDIDOS_VENDEDOR.")
    @ApiResponses({
            @ApiResponse(responseCode = "201", description = "Pedido creado"),
            @ApiResponse(responseCode = "400", description = "Datos inválidos"),
            @ApiResponse(responseCode = "401", description = "Token ausente o inválido"),
            @ApiResponse(responseCode = "403", description = "Rol insuficiente")
    })
    @PostMapping
    @PreAuthorize("hasAnyRole('PEDIDOS_ADMIN','PEDIDOS_VENDEDOR')")
    public ResponseEntity<PedidoResponse> crear(@Valid @RequestBody PedidoRequest request) {
        PedidoResponse creado = service.crear(request, usuarioActual());
        return ResponseEntity.status(HttpStatus.CREATED).body(creado);
    }

    @Operation(summary = "Cambiar estado del pedido",
            description = "Actualiza el estado y publica el evento en RabbitMQ y Kafka. "
                    + "Requiere rol PEDIDOS_ADMIN.")
    @ApiResponses({
            @ApiResponse(responseCode = "200", description = "Estado actualizado"),
            @ApiResponse(responseCode = "404", description = "Pedido inexistente"),
            @ApiResponse(responseCode = "401", description = "Token ausente o inválido"),
            @ApiResponse(responseCode = "403", description = "Rol insuficiente")
    })
    @PatchMapping("/{id}/estado")
    @PreAuthorize("hasRole('PEDIDOS_ADMIN')")
    public ResponseEntity<PedidoResponse> cambiarEstado(
            @Parameter(description = "ID del pedido", example = "1") @PathVariable Long id,
            @Valid @RequestBody EstadoRequest request) {
        boolean actualizado = service.cambiarEstado(id, request.estado());
        if (!actualizado) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(service.obtenerPorId(id));
    }

    @Operation(summary = "Cancelar pedido (DELETE)",
            description = "No borra la fila: marca el pedido como CANCELADO y publica los eventos "
                    + "de cancelación/ticket en RabbitMQ y Kafka. Requiere rol PEDIDOS_ADMIN.")
    @ApiResponses({
            @ApiResponse(responseCode = "204", description = "Pedido cancelado"),
            @ApiResponse(responseCode = "404", description = "Pedido inexistente"),
            @ApiResponse(responseCode = "401", description = "Token ausente o inválido"),
            @ApiResponse(responseCode = "403", description = "Rol insuficiente")
    })
    @DeleteMapping("/{id}")
    @PreAuthorize("hasRole('PEDIDOS_ADMIN')")
    public ResponseEntity<Void> cancelar(
            @Parameter(description = "ID del pedido", example = "1") @PathVariable Long id) {
        boolean cancelado = service.cancelar(id);
        return cancelado ? ResponseEntity.noContent().build() : ResponseEntity.notFound().build();
    }

    private String usuarioActual() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth instanceof JwtAuthenticationToken jwt) {
            return jwt.getToken().getSubject();
        }
        return auth != null ? auth.getName() : "desconocido";
    }
}
