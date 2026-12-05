import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://ahmadrastibarzoki.ir',
  trailingSlash: 'always',
  build: { format: 'directory' }
});
