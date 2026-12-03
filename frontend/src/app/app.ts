import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  imports: [RouterLink, RouterOutlet],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <header class="site-header">
      <div class="container">
        <a routerLink="/books">Library Book Manager</a>
      </div>
    </header>
    <main class="container py-4 py-md-5"><router-outlet /></main>
  `,
})
export class App {}
