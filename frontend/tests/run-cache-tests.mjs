import { build } from 'esbuild'

const bundle = await build({ entryPoints: ['tests/cache.test.ts'], bundle: true, platform: 'node', format: 'esm', write: false })
await import(`data:text/javascript;base64,${Buffer.from(bundle.outputFiles[0].contents).toString('base64')}`)
