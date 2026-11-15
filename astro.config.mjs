// @ts-check
import { defineConfig } from 'astro/config';

// Site lives at https://sokole.github.io/antarctica-journal/
export default defineConfig({
  site: 'https://sokole.github.io',
  base: '/antarctica-journal',
  trailingSlash: 'ignore',
  image: {
    // keep generated images small for school Chromebooks and Starlink data caps
    responsiveStyles: true,
  },
});
