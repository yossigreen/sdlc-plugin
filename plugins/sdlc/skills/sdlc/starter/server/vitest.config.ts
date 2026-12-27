import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    include: ['src/**/*.test.ts', 'test/**/*.test.ts'],
    globalSetup: './test/create-test-database.ts',
    // All test files share one database, so they run one at a time.
    fileParallelism: false,
  },
});
