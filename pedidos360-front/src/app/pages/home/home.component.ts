import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

import { AuthStateService } from '../../services/auth-state.service';

@Component({
  selector: 'app-home',
  imports: [RouterLink],
  standalone: true,
  template: `
    <section class="hero">
      <div class="hero-copy">
        <span class="hero-eyebrow">Plataforma logística cloud-native</span>
        <h1>Controla cada pedido,<br /><span class="grad">de punta a punta.</span></h1>
        <p class="lead">
          Pedidos360 centraliza la operación de tu tienda: inicio de sesión con Azure AD,
          API protegida, mensajería con RabbitMQ y analítica en tiempo real con Kafka.
        </p>

        <div class="hero-actions">
          @if (authState.authenticated()) {
            <a class="btn primary" routerLink="/dashboard">Ir al panel</a>
            <a class="btn ghost" routerLink="/pedidos">Gestionar pedidos</a>
          } @else {
            <button class="btn primary" type="button" (click)="login()">
              Ingresar a la plataforma
            </button>
            <a class="btn ghost" routerLink="/pedidos">Ver pedidos</a>
          }
        </div>

        <div class="hero-stats">
          <div class="hero-stat">
            <span class="num">99,9%</span>
            <span class="lbl">Disponibilidad objetivo</span>
          </div>
          <div class="hero-stat">
            <span class="num">2</span>
            <span class="lbl">Tópicos Kafka</span>
          </div>
          <div class="hero-stat">
            <span class="num">OIDC</span>
            <span class="lbl">Login con PKCE</span>
          </div>
        </div>
      </div>

      <div class="hero-visual" aria-hidden="true">
        <div class="mock">
          <div class="mock-top">
            <span class="dot"></span><span class="dot"></span><span class="dot"></span>
            <span class="mock-title">Panel de pedidos</span>
          </div>
          <div class="mock-kpis">
            <div><span>Pedidos</span><strong>128</strong></div>
            <div><span>Ingresos</span><strong>$4,2M</strong></div>
            <div><span>Entregados</span><strong>96%</strong></div>
          </div>
          <div class="mock-row">
            <span class="pill RECIBIDO">Recibido</span>
            <span class="who">#1042 · Ana Pérez</span>
            <strong>$129.990</strong>
          </div>
          <div class="mock-row">
            <span class="pill EN_PREPARACION">Preparando</span>
            <span class="who">#1041 · Carlos Ruiz</span>
            <strong>$84.500</strong>
          </div>
          <div class="mock-row">
            <span class="pill ENVIADO">Enviado</span>
            <span class="who">#1040 · María Soto</span>
            <strong>$312.000</strong>
          </div>
          <div class="mock-row">
            <span class="pill ENTREGADO">Entregado</span>
            <span class="who">#1039 · Diego Vera</span>
            <strong>$56.990</strong>
          </div>
        </div>
        <div class="floating-card"><span class="pulse"></span> Kafka · evento publicado</div>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="kicker">Todo en una plataforma</span>
        <h2>Diseñada para operar, no solo para mostrar</h2>
        <p>
          Cada capa cumple un rol: identidad, seguridad, mensajería y analítica. Sin
          atajos y sin acoplar el frontend al backend.
        </p>
      </div>

      <div class="feature-grid">
        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="11" width="18" height="11" rx="2"></rect>
              <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
            </svg>
          </div>
          <h3>Autenticación</h3>
          <p>OAuth 2.0 / OpenID Connect con Authorization Code + PKCE vía MSAL v5.</p>
        </article>

        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
              <path d="m9 12 2 2 4-4"></path>
            </svg>
          </div>
          <h3>API protegida</h3>
          <p>El BFF valida firma, emisor, audiencia y expiración del JWT antes de reenviar.</p>
        </article>

        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M4 4h16v6H4z"></path>
              <path d="M4 14h16v6H4z"></path>
              <path d="M8 7h.01M8 17h.01"></path>
            </svg>
          </div>
          <h3>Mensajería</h3>
          <p>RabbitMQ con reintentos y Dead Letter Queues para eventos transaccionales.</p>
        </article>

        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 12h4l3 8 4-16 3 8h4"></path>
            </svg>
          </div>
          <h3>Streaming</h3>
          <p>Kafka con dos tópicos, consumer groups, reintentos y Dead Letter Topics.</p>
        </article>

        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 3v18h18"></path>
              <path d="m7 14 4-4 3 3 5-6"></path>
            </svg>
          </div>
          <h3>Observabilidad</h3>
          <p>Dashboard con claims, validez del token y diagnóstico del interceptor en vivo.</p>
        </article>

        <article class="feature">
          <div class="ico">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M9 11l3 3L22 4"></path>
              <path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>
            </svg>
          </div>
          <h3>Operación</h3>
          <p>CRUD de pedidos con filtros, métricas y exportación a CSV desde el panel.</p>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="kicker">Cómo funciona</span>
        <h2>Tres pasos para operar</h2>
      </div>
      <div class="steps">
        <article class="step">
          <h3>Inicia sesión</h3>
          <p>Azure AD autentica con PKCE y entrega un access token con los roles del curso.</p>
        </article>
        <article class="step">
          <h3>Gestiona pedidos</h3>
          <p>Crea, filtra y actualiza el estado desde el panel, con permisos por rol.</p>
        </article>
        <article class="step">
          <h3>Observa los eventos</h3>
          <p>Cada cambio se publica en RabbitMQ y se transmite a Kafka para analítica.</p>
        </article>
      </div>
    </section>

    <section class="cta-band">
      <div>
        <h2>¿Listo para operar con confianza?</h2>
        <p>Entra al panel y revisa el estado de la operación en segundos.</p>
      </div>
      @if (authState.authenticated()) {
        <a class="btn primary" routerLink="/dashboard">Abrir dashboard</a>
      } @else {
        <button class="btn primary" type="button" (click)="login()">Ingresar ahora</button>
      }
    </section>
  `
})
export class HomeComponent {
  constructor(protected readonly authState: AuthStateService) {}

  login(): void {
    this.authState.login();
  }
}
