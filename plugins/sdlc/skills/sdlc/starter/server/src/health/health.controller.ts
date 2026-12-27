import { Controller, Get, Inject, Logger, ServiceUnavailableException } from '@nestjs/common';
import { sql } from 'drizzle-orm';
import { DATABASE, type Database } from '../database/database.js';
import type { HealthResponse } from './health.types.js';

@Controller('health')
export class HealthController {
  private readonly logger = new Logger(HealthController.name);

  constructor(@Inject(DATABASE) private readonly database: Database) {}

  @Get()
  async check(): Promise<HealthResponse> {
    try {
      await this.database.execute(sql`select 1`);
    } catch (error) {
      this.logger.error('Database check failed', error);
      throw new ServiceUnavailableException('Database unavailable');
    }
    return { status: 'ok' };
  }
}
