import { Component } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';
import { MsalService } from '@azure/msal-angular';

import { environment } from '../environments/environment';
import { AuthStateService } from './services/auth-state.service';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, RouterLink],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  constructor(
    private readonly msal: MsalService,
    readonly authState: AuthStateService
  ) {}

  login(): void {
    this.authState.login();
  }

  logout(): void {
    this.authState.logout();
  }

  get userName(): string {
    const account = this.msal.instance.getAllAccounts()[0];
    return account?.name ?? account?.username ?? '';
  }

  get userInitials(): string {
    const nombre = this.userName.trim();
    if (!nombre) {
      return 'U';
    }
    return nombre
      .split(/\s+/)
      .slice(0, 2)
      .map((parte) => parte.charAt(0))
      .join('')
      .toUpperCase();
  }

  get ambiente(): string {
    return environment.apiGateway.enabled ? 'AWS' : 'Local';
  }

  get year(): number {
    return new Date().getFullYear();
  }
}
