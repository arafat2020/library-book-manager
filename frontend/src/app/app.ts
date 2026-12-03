import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterLink, RouterOutlet } from '@angular/router';

@Component({
  selector: 'app-root',
  imports: [RouterLink, RouterOutlet],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <header class="bg-emerald-950 text-white">
      <div class="mx-auto max-w-5xl px-4 py-4 sm:px-6">
        <a class="font-semibold focus-visible:outline-white" routerLink="/books">Library Book Manager</a>
      </div>
    </header>
    <main class="mx-auto max-w-5xl px-4 py-6 sm:px-6 md:py-10"><router-outlet /></main>
  `,
})
export class App {}
