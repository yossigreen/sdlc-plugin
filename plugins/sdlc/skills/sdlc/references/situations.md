# Situations

The stages stay the same. This is what changes. If none fits (a refactor, a design question), use the stages as they are.

## Write code and explain it
A function, algorithm or small script.
- Notes only. The intent and spec are the signature, 3-5 examples and the edge cases, agreed before any code.
- Ask the engineer for their approach first. Then compare it with yours.
- Start with the simplest correct solution, then improve it only if the constraints require it. Those are two slices.
- They must be able to state the time and space complexity, and why the better version is correct.

## Existing repo: add a feature
- Before planning: install it, run it, and run its tests. Record what already fails, so it isn't blamed on your change.
- Walk the engineer through the path the feature touches, from entry point to storage, with `file:line` references. They must be able to retell it before the design.
- Follow the repo's conventions, even where `code-standards.md` differs. Reuse what exists. Add no dependency without a decision.
- Keep the diff small. Report unrelated problems instead of fixing them.

## Existing repo: fix a bug
- Reproduce it first. If you can't, say so and gather evidence instead of guessing.
- List the likely causes and the observation that would separate them. Let the engineer choose where to look first.
- Find the root cause, not the place where it shows. They explain the cause back **before** you fix it.
- Write a failing test, then the smallest fix. Then search for the same mistake elsewhere and report it.

## Build from scratch
- Use the stack the assignment names. Otherwise recommend one the engineer already knows, because they have to defend it.
- **For a web app with no conflicting stack requirement, start from the starter:** `cp -R SKILL_DIR/starter/. .`, then follow its `README.md`. It has NestJS 12, Drizzle on Postgres, Zod, React 19 with Vite and TanStack Query, and Vitest, with formatting, linting and real-database tests already working. Commit it on its own first, so the engineer's work shows up separately. Say in the README that the project began from a personal template.
- Starter conventions: one folder per feature in `server/src`; tables in `server/src/database/schema.ts`; inject the database with `@Inject(DATABASE)`; validate input with `ZodValidationPipe`; the web app imports response types with `import type` from `@server/...`. Dates arrive in JSON as strings, so type them that way. Replace the health text in `App.tsx` with the first real screen.
- Slice 1 is the thinnest working path through every layer (for example: one table, one endpoint, one plain screen). Ranking, paging and styling come in later slices. It exposes setup problems while there's still time.
- Before setup, make sure Docker is running (`open -a Docker` starts it), then stop databases left by earlier drills: `docker ps --quiet --filter label=sdlc.starter=true | xargs docker stop`. Their data is kept. Never stop any other container.
- Then check that the ports you need are free. The starter uses 5440, 3001 and 5173; other projects often use 3000 and 5432. If something else holds a port, say what it is and ask.
- Look up current versions with the package manager instead of relying on memory.
