import { defineConfig } from 'vite';
import { viteSingleFile } from 'vite-plugin-singlefile';
const single = !!process.env.SINGLE;
export default defineConfig({ base: './', plugins: single ? [viteSingleFile({ removeViteModuleLoader: true })] : [], publicDir: single ? false : 'public', build: { outDir: single ? 'dist-single' : 'dist', target: 'es2022', assetsInlineLimit: single ? 100_000_000 : 4096, chunkSizeWarningLimit: 4000 }, server: { host: '127.0.0.1', port: 5173, strictPort: true, hmr: false, watch: { ignored: ['**/blender/**', '**/shots/**', '**/data/source/**', '**/public/**'] } } });
