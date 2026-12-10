# Pedidos360 · Frontend (Angular)

SPA de gestión de pedidos con **Angular 20** y **MSAL v5** para autenticación con Entra ID (OAuth2/OIDC, Authorization Code + PKCE).

Consume el BFF en `http://localhost:8085`, que valida el JWT y reenvía al backend. El frontend no guarda secretos: solo configura el tenant, el client ID del SPA y el scope de la API.

## Requisitos

- Node.js 22.x y npm 10+
- Backend + BFF levantados (ver repo `pedidos360-backend`)
- Tenant de Entra ID con la SPA registrada y el redirect `http://localhost:4200`

## Puertos y URLs

| Servicio | URL |
|---|---|
| SPA (dev) | http://localhost:4200 |
| SPA (Docker/nginx) | http://localhost:4200 |
| BFF consumido | http://localhost:8085 |

## Configuración

La configuración vive en `src/environments/environment.ts` (build `local`). Para otro tenant:

```bash
cp src/environments/environment.example.ts src/environments/environment.ts
# editar tenantId, spaClientId, apiClientId, authority y apiScope
```

Variables principales:

| Variable | Uso |
|---|---|
| `azure.tenantId` | Directory ID del tenant |
| `azure.spaClientId` | Client ID de la app SPA |
| `azure.apiClientId` | Client ID de la API (`pedidos-api`) |
| `apiScope` | `api://<api-client-id>/access_as_user` |
| `bffUrl` | URL del BFF (`http://localhost:8085`) |

## Levantar en desarrollo

```bash
npm ci
npm start
```

Abrir `http://localhost:4200` e iniciar sesión.

## Compilar

```bash
npm run build -- --configuration local
```

Salida en `dist/pedidos360-front/browser`. Build verificado sin errores.

## Docker

```bash
docker build -t pedidos360-front .
docker run --rm -p 4200:80 pedidos360-front
```

El `Dockerfile` compila con la configuración `local` y sirve con nginx.

## Usuarios de prueba

| Usuario | Rol |
|---|---|
| `jose@matiaspulgar.onmicrosoft.com` | `PEDIDOS_ADMIN` |
| `maria@matiaspulgar.onmicrosoft.com` | `PEDIDOS_VENDEDOR` |

La contraseña se entrega en AVA; no se publica en el repositorio.

## Repositorios relacionados

- Backend + BFF + admin: `https://github.com/mvtnight/pedidos360-backend`
- Integración y evidencias: `https://github.com/mvtnight/tienda-360`
