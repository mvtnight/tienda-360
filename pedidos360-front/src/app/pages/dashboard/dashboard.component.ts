import { Component, OnDestroy, OnInit } from '@angular/core';
import { CurrencyPipe, DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { RouterLink } from '@angular/router';
import { MsalService } from '@azure/msal-angular';
import { firstValueFrom } from 'rxjs';

import { AuthStateService } from '../../services/auth-state.service';
import { Pedido, PedidosService } from '../../services/pedidos.service';
import { environment } from '../../../environments/environment';

interface ClaimRow {
  claim: string;
  value: string;
}

function decodeExp(token: string): number {
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    return Number(payload['exp'] ?? 0);
  } catch {
    return 0;
  }
}

function tokenShort(token: string): string {
  return token.length > 56 ? `${token.slice(0, 56)}…` : token;
}

@Component({
  selector: 'app-dashboard',
  imports: [CurrencyPipe, DatePipe, RouterLink],
  standalone: true,
  template: `
    <div class="page-head">
      <div>
        <span class="kicker">Resumen operativo</span>
        <h2>Dashboard</h2>
        <p>Estado de la operación y de tu sesión en Azure AD.</p>
      </div>
      <button class="btn ghost" type="button" (click)="refrescar()" [disabled]="cargandoPedidos">
        {{ cargandoPedidos ? 'Actualizando…' : 'Actualizar datos' }}
      </button>
    </div>

    @if (cargandoPedidos) {
      <div class="kpi-grid">
        @for (i of [1, 2, 3, 4]; track i) {
          <div class="kpi">
            <div class="skeleton"><span></span><span></span><span></span></div>
          </div>
        }
      </div>
    } @else {
      <div class="kpi-grid">
        <div class="kpi">
          <span class="label">Pedidos totales</span>
          <span class="value">{{ totalPedidos }}</span>
          <span class="sub">en la operación</span>
        </div>
        <div class="kpi">
          <span class="label">Ingresos</span>
          <span class="value">{{ ingresos | currency: 'USD' : 'symbol-narrow' : '1.0-2' }}</span>
          <span class="sub">excluye cancelados</span>
        </div>
        <div class="kpi">
          <span class="label">En curso</span>
          <span class="value">{{ enCurso }}</span>
          <span class="sub">recibidos + en preparación</span>
        </div>
        <div class="kpi">
          <span class="label">Entregados</span>
          <span class="value">{{ entregados }}</span>
          <span class="sub">{{ tasaEntrega }}% del total</span>
        </div>
      </div>
    }

    <section class="card card-pad" style="margin-bottom: var(--gap)">
      <div class="card-header">
        <h3>Pedidos recientes</h3>
        <a class="btn ghost sm" routerLink="/pedidos">Ver todos</a>
      </div>

      @if (pedidosError) {
        <p class="hint error">{{ pedidosError }}</p>
      } @else if (recientes.length === 0) {
        <div class="empty">
          <span class="ico">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
              <path d="M3 6h18"></path>
              <path d="M16 10a4 4 0 0 1-8 0"></path>
            </svg>
          </span>
          <span>Todavía no hay pedidos registrados.</span>
        </div>
      } @else {
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Pedido</th>
                <th>Cliente</th>
                <th>Estado</th>
                <th>Total</th>
              </tr>
            </thead>
            <tbody>
              @for (p of recientes; track p.id) {
                <tr>
                  <td data-label="Pedido">
                    <span class="cell-id">#{{ p.id }}</span>
                    <span class="cell-sub">{{ p.createdAt | date: 'dd/MM HH:mm' }}</span>
                  </td>
                  <td data-label="Cliente">
                    <span class="cell-cliente">{{ p.cliente }}</span>
                    <span class="cell-sub">{{ p.email }}</span>
                  </td>
                  <td data-label="Estado"><span class="pill {{ p.estado }}">{{ p.estado }}</span></td>
                  <td data-label="Total" class="total">
                    {{ p.total | currency: 'USD' : 'symbol-narrow' : '1.0-2' }}
                  </td>
                </tr>
              }
            </tbody>
          </table>
        </div>
      }
    </section>

    @if (!loaded) {
      <div class="card card-pad">
        <div class="skeleton"><span></span><span></span><span></span></div>
      </div>
    } @else {
      <section class="split">
        <div class="card card-pad">
          <div class="card-header">
            <h3>Perfil (claims)</h3>
          </div>
          @for (row of claims; track row.claim) {
            <div class="claim">
              <span class="claim-name">{{ row.claim }}</span>
              <span class="claim-value">{{ row.value }}</span>
            </div>
          }
        </div>

        <div class="card card-pad">
          <div class="card-header">
            <h3>Access token (PKCE)</h3>
            <span class="pill {{ tokenVence ? 'CANCELADO' : 'ENTREGADO' }}">
              {{ tokenVence ? 'Vencido' : 'Activo' }}
            </span>
          </div>

          <div class="row">
            <span class="claim-name">Validez</span>
            <span class="claim-value {{ tokenVence ? 'vencido' : '' }}">
              {{ tokenVence ? 'VENCIDO — vuelve a iniciar sesión' : 'Vence en ' + minutosRestantes + ' min' }}
            </span>
          </div>
          <div class="row">
            <span class="claim-name">Expira</span>
            <span class="claim-value">{{ expira ? expira.toLocaleTimeString() : '—' }}</span>
          </div>

          <div class="form-actions">
            <button class="btn ghost sm" type="button" (click)="refresh()">Refrescar roles</button>
            <button class="btn ghost sm" type="button" (click)="renovar()" [disabled]="renovando">
              {{ renovando ? 'Renovando…' : 'Renovar token' }}
            </button>
            <button class="btn ghost sm" type="button" (click)="copyToken()" [disabled]="copiando">
              {{ copiando ? 'Copiando…' : 'Copiar access_token' }}
            </button>
          </div>

          @if (copiado) {
            <p class="hint ok">Token copiado al portapapeles. Úsalo en los curls del API Manager.</p>
          }
          @if (error) {
            <p class="hint error">{{ error }}</p>
          }
        </div>
      </section>
    }

    @if (loaded) {
      <section class="card card-pad">
        <div class="card-header">
          <h3>Diagnóstico API (interceptor)</h3>
        </div>
        <p class="hint">
          Verifica que el interceptor adjunte el token: headers que envía la SPA.
        </p>
        <div class="mono">GET {{ apiProbeUrl }}</div>
        <div class="mono">Authorization: Bearer {{ tokenPreview }}</div>

        <div class="form-actions">
          <button class="btn primary sm" type="button" (click)="probarApi()" [disabled]="probando">
            {{ probando ? 'Probando…' : 'Probar GET de pedidos (con token)' }}
          </button>
          <button class="btn ghost sm" type="button" (click)="copiarHeader()">
            Copiar header de ejemplo
          </button>
        </div>

        @if (headerCopiado) {
          <p class="hint ok">Header copiado. Pégalo en DevTools/Postman o en la evidencia.</p>
        }
        @if (diag) {
          <div class="diag">
            <div class="diag-line">
              <span class="pill {{ diag.ok ? 'ENTREGADO' : 'CANCELADO' }}">HTTP {{ diag.status }}</span>
              <span>
                {{ diag.ok ? 'OK: token válido y adjuntado por el interceptor' : 'Falló: el token no se adjuntó o no es válido' }}
              </span>
            </div>
            <pre>{{ diag.body }}</pre>
            <p class="hint ok">Respuesta real del backend vía BFF / API Manager · {{ diag.at }}</p>
          </div>
        }
        @if (diagError) {
          <p class="hint error">{{ diagError }}</p>
        }
      </section>
    }
  `
})
export class DashboardComponent implements OnInit, OnDestroy {
  claims: ClaimRow[] = [];
  loaded = false;
  token = '';
  tokenPreview = '(sin token)';
  expira: Date | null = null;
  minutosRestantes = 0;
  tokenVence = false;

  pedidos: Pedido[] = [];
  cargandoPedidos = true;
  pedidosError = '';

  apiProbeUrl = `${environment.apiGateway.enabled ? environment.apiGateway.baseUrl : `${environment.bffUrl}/bff`}/pedidos`;
  diag: { status: number; ok: boolean; body: string; at: string } | null = null;
  diagError = '';
  probando = false;
  headerCopiado = false;

  copiando = false;
  copiado = false;
  renovando = false;
  error = '';

  private timer: ReturnType<typeof setInterval> | undefined;

  constructor(
    private readonly msal: MsalService,
    private readonly authState: AuthStateService,
    private readonly pedidosService: PedidosService
  ) {}

  async ngOnInit(): Promise<void> {
    await Promise.all([this.cargarToken(), this.cargarPedidos()]);
    this.timer = setInterval(() => this.actualizarCuenta(), 5000);
  }

  ngOnDestroy(): void {
    if (this.timer) {
      clearInterval(this.timer);
    }
  }

  get totalPedidos(): number {
    return this.pedidos.length;
  }

  get ingresos(): number {
    return this.pedidos
      .filter((p) => p.estado !== 'CANCELADO')
      .reduce((suma, p) => suma + Number(p.total), 0);
  }

  get enCurso(): number {
    return this.pedidos.filter((p) => p.estado === 'RECIBIDO' || p.estado === 'EN_PREPARACION')
      .length;
  }

  get entregados(): number {
    return this.pedidos.filter((p) => p.estado === 'ENTREGADO').length;
  }

  get tasaEntrega(): number {
    return this.totalPedidos === 0 ? 0 : Math.round((this.entregados / this.totalPedidos) * 100);
  }

  get recientes(): Pedido[] {
    return [...this.pedidos]
      .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime())
      .slice(0, 5);
  }

  async refrescar(): Promise<void> {
    await Promise.all([this.cargarToken(), this.cargarPedidos()]);
  }

  private async cargarPedidos(): Promise<void> {
    this.cargandoPedidos = true;
    this.pedidosError = '';
    try {
      this.pedidos = await firstValueFrom(this.pedidosService.list());
    } catch (e) {
      this.pedidosError = mensajeError(e);
    } finally {
      this.cargandoPedidos = false;
    }
  }

  private async cargarToken(): Promise<void> {
    await this.authState.refreshRoles();
    const account = this.msal.instance.getAllAccounts()[0];
    const idClaims = (account?.idTokenClaims ?? {}) as Record<string, unknown>;
    const name = String(idClaims['name'] ?? '');
    const email = String(idClaims['email'] ?? idClaims['preferred_username'] ?? '');
    const oid = String(idClaims['oid'] ?? '');
    const roles = this.authState.roles();

    this.token = '';
    try {
      this.token = await this.authState.getAccessToken();
    } catch {
      this.token = '';
    }
    if (this.token) {
      const exp = decodeExp(this.token);
      this.expira = exp ? new Date(exp * 1000) : null;
      this.tokenPreview = tokenShort(this.token);
    } else {
      this.expira = null;
      this.tokenPreview = '(sin token)';
    }
    this.actualizarCuenta();

    this.claims = [
      { claim: 'nombre', value: name || '—' },
      { claim: 'email', value: email || '—' },
      { claim: 'oid (subject)', value: oid || '—' },
      { claim: 'roles (access_token)', value: roles.length ? roles.join(', ') : '(ninguno)' }
    ];
    this.loaded = true;
  }

  private actualizarCuenta(): void {
    if (!this.expira) {
      this.tokenVence = true;
      this.minutosRestantes = 0;
      return;
    }
    this.minutosRestantes = Math.max(0, Math.floor((this.expira.getTime() - Date.now()) / 60000));
    this.tokenVence = this.minutosRestantes <= 0;
  }

  async refresh(): Promise<void> {
    await this.authState.refreshRoles();
    const roles = this.authState.roles();
    const row = this.claims.find((c) => c.claim.startsWith('roles'));
    if (row) {
      row.value = roles.length ? roles.join(', ') : '(ninguno)';
    }
    await this.cargarToken();
  }

  async renovar(): Promise<void> {
    this.renovando = true;
    this.error = '';
    this.copiado = false;
    try {
      await this.authState.getAccessToken();
      await this.cargarToken();
      if (this.token) {
        this.error = '';
      } else {
        this.error = 'No se pudo renovar el token. Comprueba la sesión en Azure AD.';
      }
    } catch {
      this.error = 'No se pudo renovar en silencio. Inicia sesión de nuevo si el token venció.';
    } finally {
      this.renovando = false;
    }
  }

  async copyToken(): Promise<void> {
    this.copiando = true;
    this.copiado = false;
    this.error = '';
    try {
      const token = this.token || (await this.authState.getAccessToken());
      await navigator.clipboard.writeText(token);
      this.copiado = true;
    } catch {
      this.error = 'No se pudo copiar el token.';
    } finally {
      this.copiando = false;
    }
  }

  async probarApi(): Promise<void> {
    this.probando = true;
    this.diag = null;
    this.diagError = '';
    this.headerCopiado = false;
    try {
      const token = this.token || (await this.authState.getAccessToken());
      this.tokenPreview = token ? tokenShort(token) : '(sin token)';
      const pedidos = await firstValueFrom(this.pedidosService.list());
      this.diag = {
        status: 200,
        ok: true,
        body: JSON.stringify(pedidos, null, 2).slice(0, 900),
        at: new Date().toLocaleTimeString()
      };
    } catch (e) {
      const http = e as { status?: number };
      const status = http.status ?? 0;
      this.diag = {
        status,
        ok: false,
        body: this.cuerpoDiagnostico(e),
        at: new Date().toLocaleTimeString()
      };
    } finally {
      this.probando = false;
    }
  }

  private cuerpoDiagnostico(e: unknown): string {
    if (e instanceof HttpErrorResponse) {
      const dato =
        typeof e.error === 'string'
          ? e.error
          : e.error
            ? JSON.stringify(e.error, null, 2).slice(0, 400)
            : e.message ?? '';
      return `status ${e.status}\n${dato}`;
    }
    return String(e);
  }

  async copiarHeader(): Promise<void> {
    this.headerCopiado = false;
    try {
      const token = this.token || (await this.authState.getAccessToken());
      const texto = `GET ${this.apiProbeUrl}\nAuthorization: Bearer ${token}`;
      await navigator.clipboard.writeText(texto);
      this.headerCopiado = true;
    } catch {
      this.diagError = 'No se pudo copiar el header.';
    }
  }
}

function mensajeError(e: unknown): string {
  if (e instanceof HttpErrorResponse) {
    if (e.status === 401) {
      return 'No autorizado (401): vuelve a iniciar sesión para renovar el token.';
    }
    if (e.status === 403) {
      return 'Prohibido (403): tu usuario no tiene permisos para ver esta información.';
    }
    if (e.status === 0) {
      return 'Sin conexión (0): el navegador bloqueó la petición o no hay red.';
    }
    return `Error HTTP ${e.status}: ${e.statusText}`;
  }
  if (e instanceof Error) {
    return e.message || String(e);
  }
  return 'No se pudieron cargar los pedidos.';
}
