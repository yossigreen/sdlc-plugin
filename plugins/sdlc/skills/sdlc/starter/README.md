# App

## Run it

Requires Node 24 and Docker.

```sh
npm install
cp .env.example .env
npm run db:up
npm run db:migrate
npm run dev
```

Open http://localhost:5173. The API runs on http://localhost:3001/api.

`npm run check` runs formatting, lint, type checks and all tests. The tests need the database running.
