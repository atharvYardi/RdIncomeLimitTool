import { CommonModule } from '@angular/common';
import { Component, EventEmitter, HostListener, Input, Output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  HELP_ARTICLES,
  HELP_GROUPS,
  HOME_ARTICLE_IDS,
  HelpArticle,
  HelpBlock,
  RELEASE_NOTES,
} from './help-center-content';

/** Kept for ApiService.getManual(); the Help window itself no longer needs the API. */
export interface ManualSection {
  heading: string;
  body: string;
}

export interface ManualContent {
  title: string;
  subtitle: string;
  workflow: string;
  sections: ManualSection[];
}

const HOME_ID = 'home';

@Component({
  selector: 'app-help-manual',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './help-manual.component.html',
  styleUrl: './help-manual.component.scss',
})
export class HelpManualComponent {
  /** Application title, shown as "<title> Help". */
  @Input() appTitle = '';
  @Output() closed = new EventEmitter<void>();

  readonly groups = HELP_GROUPS;
  readonly releaseNotes = RELEASE_NOTES;

  tab: 'help' | 'release' = 'help';
  activeId = HOME_ID;
  query = '';
  navCollapsed = false;
  copied = false;
  private readonly expanded = new Set<string>();

  get articles(): HelpArticle[] {
    return HELP_ARTICLES;
  }

  get homeArticles(): HelpArticle[] {
    return HOME_ARTICLE_IDS.map((id) => this.byId(id)).filter((a): a is HelpArticle => !!a);
  }

  get current(): HelpArticle | null {
    return this.activeId === HOME_ID ? null : (this.byId(this.activeId) ?? null);
  }

  get searching(): boolean {
    return this.query.trim().length > 0;
  }

  get results(): HelpArticle[] {
    const q = this.query.trim().toLowerCase();
    if (!q) {
      return [];
    }
    return HELP_ARTICLES.filter((a) => a.title.toLowerCase().includes(q) || this.plainText(a).toLowerCase().includes(q));
  }

  articlesIn(groupId: string): HelpArticle[] {
    return HELP_ARTICLES.filter((a) => a.group === groupId);
  }

  groupTitle(groupId: string): string {
    return HELP_GROUPS.find((g) => g.id === groupId)?.title ?? '';
  }

  isExpanded(groupId: string): boolean {
    return this.expanded.has(groupId);
  }

  toggleGroup(groupId: string): void {
    if (this.expanded.has(groupId)) {
      this.expanded.delete(groupId);
    } else {
      this.expanded.add(groupId);
    }
  }

  select(id: string): void {
    this.tab = 'help';
    this.query = '';
    this.activeId = id;
    const art = this.byId(id);
    if (art) {
      this.expanded.add(art.group);
    }
  }

  showTab(tab: 'help' | 'release'): void {
    this.tab = tab;
  }

  toggleNav(): void {
    this.navCollapsed = !this.navCollapsed;
  }

  close(): void {
    this.closed.emit();
  }

  @HostListener('document:keydown.escape')
  onEscape(): void {
    this.close();
  }

  // ── share / print / new window ────────────────────────────────────────────

  async share(): Promise<void> {
    const text = this.activeId === HOME_ID || !this.current ? this.allText() : `${this.current.title}\n\n${this.plainText(this.current)}`;
    try {
      await navigator.clipboard.writeText(text);
      this.copied = true;
      setTimeout(() => (this.copied = false), 1800);
    } catch {
      /* clipboard unavailable: ignore */
    }
  }

  print(): void {
    const arts = this.current ? [this.current] : this.articles;
    this.openWindow(arts, true);
  }

  openInNewWindow(): void {
    this.openWindow(this.current ? [this.current] : this.articles, false);
  }

  // ── helpers ───────────────────────────────────────────────────────────────

  private byId(id: string): HelpArticle | undefined {
    return HELP_ARTICLES.find((a) => a.id === id);
  }

  private plainText(a: HelpArticle): string {
    return a.blocks.map((b) => this.blockText(b)).join('\n\n');
  }

  private blockText(b: HelpBlock): string {
    switch (b.t) {
      case 'p':
      case 'h':
      case 'tip':
        return b.text;
      case 'ol':
        return b.items.map((it, i) => `${i + 1}. ${it}`).join('\n');
      case 'ul':
        return b.items.map((it) => `• ${it}`).join('\n');
      case 'table':
        return [b.head.join(' | '), ...b.rows.map((r) => r.join(' | '))].join('\n');
    }
  }

  private allText(): string {
    return HELP_ARTICLES.map((a) => `${a.title}\n\n${this.plainText(a)}`).join('\n\n----\n\n');
  }

  private static esc(s: string): string {
    return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  private blockHtml(b: HelpBlock): string {
    const e = HelpManualComponent.esc;
    switch (b.t) {
      case 'p':
        return `<p>${e(b.text)}</p>`;
      case 'h':
        return `<h3>${e(b.text)}</h3>`;
      case 'tip':
        return `<p class="tip">${e(b.text)}</p>`;
      case 'ol':
        return `<ol>${b.items.map((i) => `<li>${e(i)}</li>`).join('')}</ol>`;
      case 'ul':
        return `<ul>${b.items.map((i) => `<li>${e(i)}</li>`).join('')}</ul>`;
      case 'table':
        return (
          `<table><thead><tr>${b.head.map((h) => `<th>${e(h)}</th>`).join('')}</tr></thead><tbody>` +
          b.rows.map((r) => `<tr>${r.map((c) => `<td>${e(c)}</td>`).join('')}</tr>`).join('') +
          `</tbody></table>`
        );
    }
  }

  private openWindow(arts: HelpArticle[], andPrint: boolean): void {
    const e = HelpManualComponent.esc;
    const body = arts.map((a) => `<h2>${e(a.title)}</h2>${a.blocks.map((b) => this.blockHtml(b)).join('')}`).join('<hr>');
    const html =
      `<!doctype html><html><head><meta charset="utf-8"><title>${e(this.appTitle)} Help</title><style>` +
      `body{font-family:Segoe UI,Arial,sans-serif;color:#212121;margin:24px;line-height:1.5;font-size:14px}` +
      `h1{font-size:20px;color:#005db9}h2{font-size:17px;margin:18px 0 6px}h3{font-size:15px}` +
      `table{border-collapse:collapse;margin:8px 0}th,td{border:1px solid #ccc;padding:4px 10px;text-align:left;vertical-align:top}` +
      `th{background:#e6f3fb;color:#005db9}.tip{background:#e6f3fb;border-left:3px solid #0072ce;padding:6px 10px}` +
      `hr{border:0;border-top:1px solid #ddd;margin:20px 0}` +
      `</style></head><body><h1>${e(this.appTitle)} Help</h1>${body}</body></html>`;
    const w = window.open('', '_blank', 'width=900,height=700');
    if (!w) {
      return;
    }
    w.document.open();
    w.document.write(html);
    w.document.close();
    if (andPrint) {
      w.focus();
      w.print();
    }
  }
}
