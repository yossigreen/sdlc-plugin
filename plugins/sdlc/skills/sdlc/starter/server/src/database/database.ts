import { drizzle, type NodePgDatabase } from 'drizzle-orm/node-postgres';
import type { Pool } from 'pg';
import * as schema from './schema.js';

/** Injection token. Drizzle's database is an object, not a class, so Nest can't find it by type. */
export const DATABASE = Symbol('DATABASE');

export type Database = NodePgDatabase<typeof schema>;

export function createDatabase(pool: Pool): Database {
  return drizzle(pool, { schema });
}
