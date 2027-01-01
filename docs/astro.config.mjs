// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
  site: 'https://tirth-dholakia.github.io',
  // Case-sensitive: must match the repository name. Links inside pages start with it too.
  base: '/DanavBox',
  integrations: [
    starlight({
      title: 'DanavBox',
      description: 'A small, modular PHP development stack for WSL2, run with one command.',
      favicon: '/favicon.svg',
      social: [
        { icon: 'github', label: 'GitHub', href: 'https://github.com/tirth-dholakia/DanavBox' },
      ],
      editLink: { baseUrl: 'https://github.com/tirth-dholakia/DanavBox/edit/main/docs/' },
      customCss: ['./src/styles/custom.css'],
      sidebar: [
        {
          label: 'Getting started',
          items: [
            'getting-started/installation',
            'getting-started/quick-start',
            'getting-started/configuration',
          ],
        },
        {
          label: 'Features',
          items: [
            'features/local-https',
            'features/multi-php',
            'features/frontend-tooling',
            'features/wildcard-dns',
            'features/reverse-proxy',
            'features/sharing',
            'features/xdebug-logging',
            'features/control-panel',
          ],
        },
        {
          label: 'Services',
          items: [
            'services/databases',
            'services/optional-profiles',
            'services/storage-search-postgresql',
            'services/mongodb-memcached',
          ],
        },
        {
          label: 'Reference',
          items: ['reference/cli-reference', 'reference/troubleshooting'],
        },
      ],
    }),
  ],
});
