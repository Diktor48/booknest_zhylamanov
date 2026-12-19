import type { Filters } from '../../../shared/model/books';
import { defaultFilters, isGenre, isSortOrder } from '../../../shared/model/filters';

export function readCatalogParams(params: URLSearchParams) {
  const defaults = defaultFilters();
  const genre = params.get('genre');
  const sort = params.get('sort');
  const rawPage = params.get('page') ?? '';
  const number = /^[1-9]\d*$/.test(rawPage) ? Number(rawPage) : 1;
  const filters: Filters = {
    query: (params.get('q') ?? '').slice(0, 100),
    genre: isGenre(genre) ? genre : defaults.genre,
    sort: isSortOrder(sort) ? sort : defaults.sort,
    available: params.get('available') === '1',
  };
  return { filters, page: Number.isSafeInteger(number) ? number : 1 };
}

export function catalogParams(filters: Filters, page = 1): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.query) params.set('q', filters.query);
  if (filters.genre !== 'all') params.set('genre', filters.genre);
  if (filters.sort !== 'relevance') params.set('sort', filters.sort);
  if (filters.available) params.set('available', '1');
  if (page > 1) params.set('page', String(page));
  return params;
}
