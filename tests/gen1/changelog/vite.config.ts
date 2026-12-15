// ============================================================================================== //
// Next Gen Edge-Capable AI — GEN 1                                                               //
//     Creator(s): Baobob Miller & ChatGPT                                                        //
// ============================================================================================== //
// vite.config.ts                                    tests/gen1/changelog                         //
// (Rev. v1.0.0-alpha)                                                                            //
// Creation: (2026-12-15)                      Last Revision: (2026-12-15)                        //
// By: Baobob Miller & ChatGPT                 By: Baobob Miller & ChatGPT                        //
//                                                                                                //
// Description:                                                                                   //
//     Compile the actual Svelte components outside the application router.                       //
// ============================================================================================== //

import { defineConfig } from 'vite';
import { svelte, vitePreprocess } from '@sveltejs/vite-plugin-svelte';
import { fileURLToPath } from 'node:url';

export default defineConfig({
  plugins: [
    {
      name: 'fixture-sveltekit-browser-environment',
      resolveId(id) { if (id === '$app/environment') return '\0fixture-environment'; },
      load(id) { if (id === '\0fixture-environment') return 'export const browser=true, dev=true, building=false, version="fixture";'; }
    },
    svelte({ configFile: false, preprocess: vitePreprocess() })
  ],
  resolve: { alias: { '$lib': fileURLToPath(new URL('../../../src/lib', import.meta.url)) }, dedupe: ['svelte'] },
  define: { APP_VERSION: JSON.stringify('0.14.0+gen1.regression'), APP_BUILD_HASH: JSON.stringify('fixture'), APP_BUILD_CHANNEL: JSON.stringify('dev'), APP_LICENSES: '[]' },
  publicDir: 'static',
  server: { host: '127.0.0.1', port: 4177, strictPort: true },
  optimizeDeps: { esbuildOptions: { target: 'es2022' } }
});
