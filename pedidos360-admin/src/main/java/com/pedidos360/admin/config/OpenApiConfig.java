package com.pedidos360.admin.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Documentación OpenAPI 3 del microservicio admin.
 *
 * <p>Swagger UI: {@code /swagger-ui.html} · JSON: {@code /v3/api-docs}</p>
 *
 * <p>Los endpoints /admin/** exigen un access_token con rol {@code PEDIDOS_ADMIN}.
 * El esquema {@code bearerAuth} permite pegarlo en Swagger UI con "Authorize".</p>
 */
@Configuration
public class OpenApiConfig {

    private static final String BEARER_SCHEME = "bearerAuth";

    @Bean
    public OpenAPI adminOpenAPI() {
        return new OpenAPI()
                .info(new Info()
                        .title("Pedidos360 Admin API")
                        .version("1.0.0")
                        .description("""
                                Administración de la mensajería de Pedidos360.

                                Gestiona colas/exchanges de RabbitMQ (`AmqpAdmin`) y tópicos,
                                grupos y eventos de Kafka (`AdminClient`).

                                Requiere rol `PEDIDOS_ADMIN`. Usa "Authorize" con el access_token
                                de Azure AD que copia la SPA.
                                """))
                .addSecurityItem(new SecurityRequirement().addList(BEARER_SCHEME))
                .components(new Components().addSecuritySchemes(BEARER_SCHEME,
                        new SecurityScheme()
                                .name(BEARER_SCHEME)
                                .type(SecurityScheme.Type.HTTP)
                                .scheme("bearer")
                                .bearerFormat("JWT")
                                .description("Access token de Azure AD con rol PEDIDOS_ADMIN.")));
    }
}
