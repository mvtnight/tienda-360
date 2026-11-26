import { Injectable, signal } from '@angular/core';
import { MsalService } from '@azure/msal-angular';

import { environment } from '../../environments/environment';

function decodeRolesFromAccessToken(token: string): string[] {
  try {
    const payload = JSON.parse(atob(token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')));
    const roles: unknown = payload['roles'];
    return Array.isArray(roles) ? (roles as string[]).map((r) => r.toUpperCase()) : [];
  } catch {
    return [];
  }
}

@Injectable({ providedIn: 'root' })
export class AuthStateService {
  private readonly isAuthenticated = signal(false);
  private readonly userRoles = signal<string[]>([]);
  private readonly loginErrorSignal = signal('');

  constructor(private readonly msal: MsalService) {
    const account = this.msal.instance.getAllAccounts()[0];
    if (account) {
      this.isAuthenticated.set(true);
      void this.refreshRoles();
    }
  }

  authenticated = this.isAuthenticated.asReadonly();
  roles = this.userRoles.asReadonly();
  loginError = this.loginErrorSignal.asReadonly();

  /**
   * Inicia el flujo Authorization Code + PKCE.
   *
   * IMPORTANTE: MsalService.loginRedirect() devuelve un Observable frío
   * (from(this.instance.loginRedirect(...))). Sin .subscribe() el redirect
   * a Azure AD nunca se ejecuta. Se piden los scopes de la API en el propio
   * login para que el consentimiento quede concedido antes de llamar al BFF.
   */
  login(): void {
    this.loginErrorSignal.set('');
    this.msal
      .loginRedirect({ scopes: ['openid', 'profile', environment.apiScope] })
      .subscribe({
        error: (e) => this.registrarErrorLogin(e)
      });
  }

  logout(): void {
    this.loginErrorSignal.set('');
    this.msal.logoutRedirect().subscribe({
      error: (e) => this.registrarErrorLogin(e)
    });
  }

  limpiarErrorLogin(): void {
    this.loginErrorSignal.set('');
  }

  private registrarErrorLogin(e: unknown): void {
    console.error('MSAL login/logout error', e);
    const detalle = e as { errorMessage?: string; message?: string };
    this.loginErrorSignal.set(
      detalle?.errorMessage || detalle?.message || 'No se pudo iniciar el flujo de autenticación.'
    );
  }

  /**
   * Obtiene en silencio un access_token para el BFF y extrae el claim
   * `roles` (app roles de Azure AD). Si falla (token expirado o permiso
   * no concedido) deja vacío el set de roles.
   */
  async refreshRoles(): Promise<void> {
    const account = this.msal.instance.getAllAccounts()[0];
    if (!account) {
      this.isAuthenticated.set(false);
      this.userRoles.set([]);
      return;
    }
    this.isAuthenticated.set(true);
    try {
      const response = await this.msal.instance.acquireTokenSilent({
        account,
        scopes: [environment.apiScope]
      });
      this.userRoles.set(decodeRolesFromAccessToken(response.accessToken));
    } catch {
      this.userRoles.set([]);
    }
  }

  hasRole(role: string): boolean {
    return this.userRoles().includes(role);
  }

  /**
   * Obtiene en silencio el access_token de la API (PKCE / Authorization Code).
   * Útil para evidencia: copiar el token y usarlo en curls contra el API Manager.
   */
  async getAccessToken(): Promise<string> {
    const account = this.msal.instance.getAllAccounts()[0];
    if (!account) {
      throw new Error('No hay sesión iniciada');
    }
    const response = await this.msal.instance.acquireTokenSilent({
      account,
      scopes: [environment.apiScope]
    });
    return response.accessToken;
  }
}