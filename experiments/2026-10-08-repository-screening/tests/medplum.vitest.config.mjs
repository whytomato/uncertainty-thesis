import { defineConfig } from '../work/repos/medplum-transfer-center-demo/node_modules/vitest/dist/config.js';
export default defineConfig({ test: { include: ['tests/medplum-bed.smoke.ts'], environment: 'jsdom', globals: true, setupFiles: ['work/repos/medplum-transfer-center-demo/src/test.setup.ts'] } });
