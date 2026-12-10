# pedidos360-bff

Backend for Frontend (Spring Boot 3, Java 21) que valida el JWT de Entra ID y reenvía las peticiones al backend con el mismo `Bearer`.

- Puerto: **8085**
- Health: `http://localhost:8085/health`

## Responsabilidades

- Validar firma RS256 contra JWKS, issuer, audience y expiración.
- Reenviar `/api/pedidos/**` al backend (`PEDIDOS_API_URL`).
- CORS restringido al origen de la SPA.
- No expone lógica de negocio ni guarda tokens.

## Ejecutar

```bash
./mvnw spring-boot:run        # Linux/macOS
.\mvnw.cmd spring-boot:run    # Windows
```

Variables:

| Variable | Default |
|---|---|
| `PEDIDOS_API_URL` | `http://localhost:8090` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:4200` |
| `AZURE_TENANT_ID` | tenant del curso |
| `AZURE_EXPOSED_APP_CLIENT_ID` | client ID de la API |
