import { drizzle } from 'drizzle-orm/node-postgres';
import { migrate } from 'drizzle-orm/node-postgres/migrator';
import { Client } from 'pg';

const SERVER_URL = process.env.TEST_POSTGRES_URL ?? 'postgres://app:app@localhost:5440';
const TEST_DATABASE_NAME = 'app_test';

/** Runs once before all tests: recreates an empty test database and applies every migration. */
export default async function createTestDatabase(): Promise<void> {
  const adminClient = new Client({ connectionString: `${SERVER_URL}/postgres` });
  await adminClient.connect();
  await adminClient.query(`drop database if exists ${TEST_DATABASE_NAME} with (force)`);
  await adminClient.query(`create database ${TEST_DATABASE_NAME}`);
  await adminClient.end();

  const testDatabaseUrl = `${SERVER_URL}/${TEST_DATABASE_NAME}`;
  const testClient = new Client({ connectionString: testDatabaseUrl });
  await testClient.connect();
  await migrate(drizzle(testClient), { migrationsFolder: './drizzle' });
  await testClient.end();

  // The test processes inherit this, so the app under test connects to the test database.
  process.env.DATABASE_URL = testDatabaseUrl;
}
