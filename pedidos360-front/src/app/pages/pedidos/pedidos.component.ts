import { Component, OnDestroy, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { CurrencyPipe, DatePipe } from '@angular/common';
import { HttpErrorResponse } from '@angular/common/http';
import { firstValueFrom } from 'rxjs';

import { AuthStateService } from '../../services/auth-state.service';
import {
  CreatePedidoRequest,
  EstadoPedido,
  Pedido,
  PedidosService
} from '../../services/pedidos.service';

@Component({
  selector: 'app-pedidos',
  imports: [FormsModule, CurrencyPipe, DatePipe],
  standalone: true,
  template: `
    <div class="page-head">
      <div>
        <span class="kicker">Operación</span>
        <h2>Pedidos</h2>
        <p>Gestiona el ciclo completo: alta, seguimiento y cancelación.</p>
      </div>
      <div class="form-actions" style="margin: 0">
        @if (canCreate) {
          <button class="btn primary" type="button" (click)="mostrarFormulario = !mostrarFormulario">
            {{ mostrarFormulario ? 'Ocultar formulario' : 'Nuevo pedido' }}
          </button>
        }
        <button class="btn ghost" type="button" (click)="cargar()" [disabled]="loading">
          Actualizar
        </button>
      </div>
    </div>

    @if (error) {
      <div class="banner error" role="alert">
        <span>{{ error }}</span>
        <button class="btn link" type="button" (click)="cargar()">Reintentar</button>
      </div>
    }

    @if (mensaje) {
      <div class="toast" role="status">
        <span class="dot"></span>
        <span>{{ mensaje }}</span>
        <button class="btn link" type="button" (click)="mensaje = ''">Cerrar</button>
      </div>
    }

    @if (canCreate && mostrarFormulario) {
      <section class="card card-pad" style="margin-bottom: var(--gap)">
        <div class="card-header">
          <h3>Nuevo pedido</h3>
          <span class="hint">Requiere rol PEDIDOS_ADMIN o PEDIDOS_VENDEDOR</span>
        </div>

        <div class="form-grid">
          <label class="field">
            Cliente
            <input [(ngModel)]="form.cliente" name="cliente" required placeholder="Nombre del cliente" />
          </label>
          <label class="field">
            Email
            <input [(ngModel)]="form.email" name="email" required placeholder="cliente@correo.com" />
          </label>
        </div>

        <label class="field">
          Items (uno por línea)
          <textarea
            [(ngModel)]="formItems"
            name="items"
            rows="3"
            placeholder="Laptop Pro 16&#10;Teclado mecánico"
          ></textarea>
        </label>

        <div class="form-grid">
          <label class="field">
            Total (USD)
            <input
              [(ngModel)]="form.total"
              name="total"
              type="number"
              min="0"
              step="0.01"
              required
              placeholder="0.00"
            />
          </label>
        </div>

        <div class="form-actions">
          <button class="btn primary" type="button" (click)="crear()" [disabled]="creating || !formCargado">
            {{ creating ? 'Creando…' : 'Crear pedido' }}
          </button>
          <button class="btn ghost" type="button" (click)="limpiarFormulario()">Limpiar</button>
        </div>
      </section>
    }

    <div class="kpi-grid">
      <div class="kpi">
        <span class="label">Pedidos</span>
        <span class="value">{{ pedidos.length }}</span>
        <span class="sub">{{ filtrados.length }} visibles con el filtro actual</span>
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
        <span class="label">Cancelados</span>
        <span class="value">{{ cancelados }}</span>
        <span class="sub">evento de cancelación publicado</span>
      </div>
    </div>

    <section class="card card-pad">
      <div class="card-header">
        <h3>Listado</h3>
        @if (canAdmin) {
          <span class="hint">Rol PEDIDOS_ADMIN: cambia estado y cancela.</span>
        } @else {
          <span class="hint">Modo lectura: tu rol no permite cambiar estado ni cancelar (403).</span>
        }
      </div>

      <div class="toolbar">
        <label class="search">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="11" cy="11" r="8"></circle>
            <path d="m21 21-4.3-4.3"></path>
          </svg>
          <input
            [(ngModel)]="busqueda"
            name="busqueda"
            placeholder="Buscar por cliente, email o #pedido"
          />
        </label>

        <select [(ngModel)]="filtroEstado" name="filtroEstado" aria-label="Filtrar por estado">
          <option value="TODOS">Todos los estados</option>
          @for (e of estados; track e) {
            <option [value]="e">{{ etiquetaEstado(e) }}</option>
          }
        </select>

        <span class="spacer"></span>

        <button class="btn ghost sm" type="button" (click)="exportarCsv()" [disabled]="filtrados.length === 0">
          Exportar CSV
        </button>
      </div>

      @if (loading) {
        <div class="skeleton">
          <span></span><span></span><span></span><span></span><span></span>
        </div>
      } @else if (filtrados.length === 0) {
        <div class="empty">
          <span class="ico">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
              <path d="M3 6h18"></path>
              <path d="M16 10a4 4 0 0 1-8 0"></path>
            </svg>
          </span>
          <strong>{{ pedidos.length === 0 ? 'No hay pedidos registrados' : 'Sin resultados' }}</strong>
          <span>{{ pedidos.length === 0 ? 'Crea el primero con el botón "Nuevo pedido".' : 'Prueba con otro cliente, email o estado.' }}</span>
        </div>
      } @else {
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Pedido</th>
                <th>Cliente</th>
                <th>Items</th>
                <th>Estado</th>
                <th>Total</th>
                @if (canAdmin) {
                  <th>Acciones</th>
                }
              </tr>
            </thead>
            <tbody>
              @for (p of filtrados; track p.id) {
                <tr>
                  <td data-label="Pedido">
                    <span class="cell-id">#{{ p.id }}</span>
                    <span class="cell-sub">{{ p.createdAt | date: 'dd/MM/yy HH:mm' }}</span>
                  </td>
                  <td data-label="Cliente">
                    <span class="cell-cliente">{{ p.cliente }}</span>
                    <span class="cell-sub">{{ p.email }}</span>
                  </td>
                  <td class="items" data-label="Items">{{ p.items.join(', ') }}</td>
                  <td data-label="Estado"><span class="pill {{ p.estado }}">{{ etiquetaEstado(p.estado) }}</span></td>
                  <td data-label="Total" class="total">
                    {{ p.total | currency: 'USD' : 'symbol-narrow' : '1.0-2' }}
                  </td>
                  @if (canAdmin) {
                    <td class="actions" data-label="Acciones">
                      <select
                        [value]="estadoSel(p.id)"
                        (change)="setEstado(p.id, $any($event.target).value)"
                        aria-label="Nuevo estado"
                      >
                        @for (e of estados; track e) {
                          <option [value]="e">{{ etiquetaEstado(e) }}</option>
                        }
                      </select>
                      <button
                        class="btn primary sm"
                        type="button"
                        (click)="cambiarEstado(p)"
                        [disabled]="accionId === p.id"
                      >
                        {{ accionId === p.id ? 'Guardando…' : 'Guardar' }}
                      </button>
                      <button
                        class="btn danger sm"
                        type="button"
                        (click)="cancelar(p)"
                        [disabled]="accionId === p.id || p.estado === 'CANCELADO'"
                      >
                        Cancelar
                      </button>
                    </td>
                  }
                </tr>
              }
            </tbody>
          </table>
        </div>
      }
    </section>
  `
})
export class PedidosComponent implements OnInit, OnDestroy {
  pedidos: Pedido[] = [];
  loading = false;
  creating = false;
  error = '';
  mensaje = '';
  formCargado = false;
  canCreate = false;
  canAdmin = false;
  accionId: number | null = null;
  mostrarFormulario = true;

  busqueda = '';
  filtroEstado: EstadoPedido | 'TODOS' = 'TODOS';

  estados: EstadoPedido[] = ['RECIBIDO', 'EN_PREPARACION', 'ENVIADO', 'ENTREGADO', 'CANCELADO'];
  private sel = new Map<number, EstadoPedido>();
  private toastTimer: ReturnType<typeof setTimeout> | undefined;

  form: CreatePedidoRequest = { cliente: '', email: '', items: [], total: 0 };
  formItems = '';

  constructor(
    private readonly pedidosService: PedidosService,
    private readonly authState: AuthStateService
  ) {}

  async ngOnInit(): Promise<void> {
    await this.authState.refreshRoles();
    this.canCreate =
      this.authState.hasRole('PEDIDOS_ADMIN') || this.authState.hasRole('PEDIDOS_VENDEDOR');
    this.canAdmin = this.authState.hasRole('PEDIDOS_ADMIN');
    this.formCargado = true;
    await this.cargar();
  }

  ngOnDestroy(): void {
    if (this.toastTimer) {
      clearTimeout(this.toastTimer);
    }
  }

  get filtrados(): Pedido[] {
    const q = this.busqueda.trim().toLowerCase();
    return this.pedidos
      .filter((p) => this.filtroEstado === 'TODOS' || p.estado === this.filtroEstado)
      .filter(
        (p) =>
          !q ||
          p.cliente.toLowerCase().includes(q) ||
          p.email.toLowerCase().includes(q) ||
          String(p.id).includes(q)
      )
      .sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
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

  get cancelados(): number {
    return this.pedidos.filter((p) => p.estado === 'CANCELADO').length;
  }

  etiquetaEstado(estado: EstadoPedido): string {
    const etiquetas: Record<EstadoPedido, string> = {
      RECIBIDO: 'Recibido',
      EN_PREPARACION: 'En preparación',
      ENVIADO: 'Enviado',
      ENTREGADO: 'Entregado',
      CANCELADO: 'Cancelado'
    };
    return etiquetas[estado];
  }

  estadoSel(id: number): EstadoPedido {
    return this.sel.get(id) ?? this.pedidos.find((p) => p.id === id)?.estado ?? 'RECIBIDO';
  }

  setEstado(id: number, estado: EstadoPedido): void {
    this.sel.set(id, estado);
  }

  async cargar(): Promise<void> {
    this.loading = true;
    this.error = '';
    try {
      this.pedidos = await firstValueFrom(this.pedidosService.list());
    } catch (e) {
      this.error = mensajeError(e);
    } finally {
      this.loading = false;
    }
  }

  async crear(): Promise<void> {
    const items = this.formItems
      .split('\n')
      .map((s) => s.trim())
      .filter(Boolean);
    if (!this.form.cliente.trim() || items.length === 0 || this.form.total <= 0) {
      this.error = 'Completa cliente, al menos un item y un total mayor a 0.';
      return;
    }
    this.creating = true;
    this.error = '';
    try {
      const creado = await firstValueFrom(this.pedidosService.create({ ...this.form, items }));
      this.limpiarFormulario();
      this.mostrarOk(`Pedido #${creado.id} creado (201).`);
      await this.cargar();
    } catch (e) {
      this.error = mensajeError(e);
    } finally {
      this.creating = false;
    }
  }

  limpiarFormulario(): void {
    this.form = { cliente: '', email: '', items: [], total: 0 };
    this.formItems = '';
  }

  async cambiarEstado(p: Pedido): Promise<void> {
    this.accionId = p.id;
    this.error = '';
    try {
      const nuevo = this.estadoSel(p.id);
      await firstValueFrom(this.pedidosService.actualizarEstado(p.id, nuevo));
      this.sel.delete(p.id);
      this.mostrarOk(`Pedido #${p.id} actualizado a ${this.etiquetaEstado(nuevo)} (200).`);
      await this.cargar();
    } catch (e) {
      this.error = mensajeError(e);
    } finally {
      this.accionId = null;
    }
  }

  async cancelar(p: Pedido): Promise<void> {
    if (!confirm(`¿Cancelar el pedido #${p.id} de ${p.cliente}?`)) {
      return;
    }
    this.accionId = p.id;
    this.error = '';
    try {
      await firstValueFrom(this.pedidosService.cancelar(p.id));
      this.mostrarOk(`Pedido #${p.id} cancelado (204).`);
      await this.cargar();
    } catch (e) {
      this.error = mensajeError(e);
    } finally {
      this.accionId = null;
    }
  }

  exportarCsv(): void {
    const filas: Array<Array<string | number>> = [
      ['ID', 'Cliente', 'Email', 'Items', 'Estado', 'Total', 'Creado']
    ];
    for (const p of this.filtrados) {
      filas.push([
        p.id,
        p.cliente,
        p.email,
        p.items.join(' | '),
        this.etiquetaEstado(p.estado),
        p.total,
        p.createdAt
      ]);
    }
    const csv = filas
      .map((fila) => fila.map((valor) => `"${String(valor).replace(/"/g, '""')}"`).join(';'))
      .join('\r\n');
    const blob = new Blob(['\uFEFF' + csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const enlace = document.createElement('a');
    enlace.href = url;
    enlace.download = `pedidos-${new Date().toISOString().slice(0, 10)}.csv`;
    enlace.click();
    URL.revokeObjectURL(url);
    this.mostrarOk(`CSV exportado con ${this.filtrados.length} pedido(s).`);
  }

  private mostrarOk(texto: string): void {
    this.mensaje = texto;
    if (this.toastTimer) {
      clearTimeout(this.toastTimer);
    }
    this.toastTimer = setTimeout(() => {
      this.mensaje = '';
    }, 4500);
  }
}

function mensajeError(e: unknown): string {
  console.error('pedidos360 error:', e);
  if (e instanceof HttpErrorResponse) {
    if (e.status === 401) {
      return 'No autorizado (401): no se adjuntó un token válido. Vuelve a iniciar sesión (Salir → Ingresar).';
    }
    if (e.status === 403) {
      return 'Prohibido (403): tu usuario no tiene el rol necesario para esta operación.';
    }
    if (e.status === 400) {
      return 'Solicitud inválida (400): revisa que todos los campos estén completos.';
    }
    if (e.status === 0) {
      return 'Sin conexión (0): el navegador bloqueó la petición (revisa CORS) o no hay internet.';
    }
    return `Error HTTP ${e.status}: ${e.statusText}`;
  }
  if (e instanceof Error) {
    return e.message && e.message.trim() ? e.message : String(e);
  }
  return 'Error inesperado al contactar el servidor.';
}
