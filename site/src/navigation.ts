import { defineRouteMiddleware, type StarlightRouteData } from '@astrojs/starlight/route-data';

type Item = StarlightRouteData['sidebar'][number];

function active(item: Item): boolean {
  return item.type === 'link' ? item.isCurrent : item.entries.some(active);
}

// Keep the active course open. Other sections need only their entry point.
function compact(item: Item, level: number): Item {
  if (item.type === 'link') return item;
  const current = active(item);
  const first = item.entries[0];
  if (!current && level < 2 && first?.type === 'link' && first.attrs['data-section']) {
    return { ...first, label: item.label };
  }
  return { ...item, entries: item.entries.map(child => compact(child, level + 1)) };
}

export const onRequest = defineRouteMiddleware(({ locals }) => {
  const route = locals.starlightRoute;
  route.sidebar = route.sidebar.map(item => compact(item, 0));
  if (route.entry.id === '404') {
    route.head = route.head.filter(({ attrs }) => attrs?.rel !== 'canonical' && attrs?.property !== 'og:url');
    route.head.push({ tag: 'meta', attrs: { name: 'robots', content: 'noindex' } });
  }
});
