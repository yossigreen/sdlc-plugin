import { Global, Logger, Module, type OnApplicationShutdown } from '@nestjs/common';
import { Pool } from 'pg';
import { loadEnvironment } from '../config/environment.js';
import { createDatabase, DATABASE } from './database.js';

function createPool(): Pool {
  const pool = new Pool({
    connectionString: loadEnvironment(process.env).DATABASE_URL,
    connectionTimeoutMillis: 5_000,
  });

  // Without this listener, losing an idle connection would crash the whole process.
  const logger = new Logger('Database');
  pool.on('error', (error) => {
    logger.error(`Idle connection lost: ${error.message}`);
  });
  return pool;
}

@Global()
@Module({
  providers: [
    { provide: Pool, useFactory: createPool },
    { provide: DATABASE, useFactory: createDatabase, inject: [Pool] },
  ],
  exports: [DATABASE],
})
export class DatabaseModule implements OnApplicationShutdown {
  constructor(private readonly pool: Pool) {}

  async onApplicationShutdown(): Promise<void> {
    await this.pool.end();
  }
}
