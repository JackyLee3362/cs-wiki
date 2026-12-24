// @pagefind/default-ui 1.6 publishes JavaScript only. Keep the interface scoped to /search/.
declare module '@pagefind/default-ui' {
  export class PagefindUI {
    constructor(options: {
      element: HTMLElement;
      baseUrl: string;
      bundlePath: string;
      showImages: boolean;
      showSubResults: boolean;
      autofocus: boolean;
      translations: { placeholder: string };
    });
    triggerSearch(query: string): void;
  }
}
