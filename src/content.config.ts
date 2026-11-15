import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Journal posts: one Markdown file per post in src/content/posts/.
// Photos live in src/assets/media/ and are referenced relative to the post file
// (e.g. ../../assets/media/2026-12-20-moss-01.jpg) so Astro can resize them.
// Videos live in public/media/video/ and are referenced as /media/video/<file>.mp4
// The web editor (Pages CMS) may save empty fields as "" or null; treat those as "not set".
const blank = (v: unknown) => (v === '' || v === null ? undefined : v);

const posts = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/posts' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      date: z.coerce.date(),
      summary: z.preprocess(blank, z.string().optional()),
      location: z.preprocess(blank, z.string().optional()),
      tags: z.preprocess(blank, z.array(z.string()).default([])),
      cover: z.preprocess(blank, image().optional()),
      cover_alt: z.preprocess(blank, z.string().optional()),
      gallery: z.preprocess(blank, z
        .array(
          z.object({
            image: image(),
            alt: z.preprocess(blank, z.string().optional()),
            caption: z.preprocess(blank, z.string().optional()),
          }),
        )
        .default([])),
      videos: z.preprocess(blank, z
        .array(
          z.object({
            file: z.string(),
            poster: z.preprocess(blank, z.string().optional()),
            caption: z.preprocess(blank, z.string().optional()),
          }),
        )
        .default([])),
      album_link: z.preprocess(blank, z.boolean().default(true)),
      draft: z.preprocess(blank, z.boolean().default(false)),
    }),
});

export const collections = { posts };
