package com.pedidos360.backend.config;

import io.swagger.v3.oas.models.Components;
import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Contact;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.info.License;
import io.swagger.v3.oas.models.security.SecurityRequirement;
import io.swagger.v3.oas.models.security.SecurityScheme;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Documentación OpenAPI 3 de la API de Pedidos360.
 *
 * <p>Swagger UI: {@code /swagger-ui.html}
 * <br>JSON OpenAPI: {@code /v3/api-docs}</p>
 *
 * <p>Todos los endpoints de negocio exigen un access_token de Azure AD
 * (scope {@code api://<api-client-id>/access_as_user}). El esquema
 * {@code bearerAuth} permite pegarlo en Swagger UI con "Authorize".</p>
 */
@Configuration
public class OpenApiConfig {

    private static final String BEARER_SCHEME = "bearerAuth";

    @Bean
    public OpenAPI pedidos360OpenAPI() {
        return new OpenAPI()
                .info(new Info()
                        .title("Pedidos360 API")
                        .version("1.0.0")
                        .description("""
                                API de pedidos protegida con Azure AD (OAuth 2.0 / OpenID Connect).

                                **Flujo:** la SPA obtiene un access_token con Authorization Code + PKCE
                                y lo envía como `Authorization: Bearer <token>`. El backend valida
                                firma (JWKS), emisor, audiencia y expiración antes de ejecutar el endpoint.

                                **Roles:** `PEDIDOS_ADMIN` puede crear, cambiar estado y cancelar;
                                `PEDIDOS_VENDEDOR` puede crear; cualquier usuario autenticado puede listar.
                                """)
                        .contact(new Contact()
                                .name("Equipo Pedidos360")
                                .url("https://github.com/mvtnight/tienda-360"))
                        .license(new License().name("Uso académico · DSY1107")))
                .addSecurityItem(new SecurityRequirement().addList(BEARER_SCHEME))
                .components(new Components().addSecuritySchemes(BEARER_SCHEME,
                        new SecurityScheme()
                                .name(BEARER_SCHEME)
                                .type(SecurityScheme.Type.HTTP)
                                .scheme("bearer")
                                .bearerFormat("JWT")
                                .description("""
                                        Access token de Azure AD.
                                        En el Dashboard de la SPA usa "Copiar access_token" y pégalo aquí.
                                        """)));
    }
}
