import { getCollection, type CollectionEntry } from 'astro:content';

/** Prefix a site-relative path ("/journal/") with the deploy base ("/antarctica-journal"). */
export function url(path = '/'): string {
  if (/^https?:\/\//.test(path)) return path;
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  return `${base}/${path.replace(/^\//, '')}`;
}

/** Published posts, newest first. Drafts are shown only in `npm run dev`. */
export async function getPosts(): Promise<CollectionEntry<'posts'>[]> {
  const posts = await getCollection('posts', ({ data }) => import.meta.env.DEV || !data.draft);
  return posts.sort((a, b) => b.data.date.valueOf() - a.data.date.valueOf());
}

export function postUrl(post: CollectionEntry<'posts'>): string {
  return url(`/journal/${post.id}/`);
}

export function formatDate(d: Date): string {
  // Dates are entered as plain calendar days; format in UTC so they don't shift a day.
  return d.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric', timeZone: 'UTC' });
}

export function slugifyTag(tag: string): string {
  return tag.toLowerCase().trim().replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');
}
