# Code standards

The goal is code the engineer can read once and explain. **Current stable versions, each framework's standard conventions, and nothing that takes more than two sentences to justify.** Modern doesn't mean novel.

## Simplicity
The engineer has to read all of it within the time box. Don't add:
- **Handling for sizes beyond the stated numbers.** If the stated maximum fits in one statement or one response, don't batch or paginate. Validate the maximum and reject anything above it with a clear error.
- **Concurrency machinery nobody asked for.** One transaction and one conditional statement cover most cases. Lock ordering, advisory locks and retries need a stated requirement that the simple version gets wrong. Otherwise, put the risk in the README.
- **Tables, columns or response fields the spec doesn't use.**
- **Advanced SQL when plain SQL works.** Try `where`, `group by` and `order by` first. Use window functions, `distinct on` and CTEs only when a plain query can't do the job, and explain them in the design.
- **Guards for inputs nobody mentioned.** If an odd value makes the database fail, the transaction rolls back and the user gets an error. That is enough.
- **Extra files.** A small feature is one folder with a controller and a service. Keep a type next to its only user, and don't create a helper that's used once.

## Readability
- Descriptive names. No single-letter or abbreviated names, including in callbacks.
- One statement per line. No nested ternaries, dense one-liners or clever tricks.
- Small functions that do one thing. Return early instead of nesting.
- Comments explain why, never what.
- The project's formatter and linter decide style. From scratch, set them up in slice 1.

## Design
- The minimum that meets the spec. No abstraction until a second use exists.
- Group code by feature. Keep business rules out of controllers and UI components. Where a rule decides what to change, write it as a pure function over plain data, so it can be tested and predicted without a database.
- Strict types. No `any`, and no casts that hide a problem. Derive types from schemas where possible.
- Validate input at the boundary and trust it inside.
- **The server decides state from its own data.** Never store a value the browser sends about the state it saw. Check it as a condition of the write instead, and answer 409 if the state has changed since.
- Handle the failures named in the spec. Return clear errors without leaking internals.
- **Few statuses.** Each status must change what the code does next. Check every time limit and precondition before acting, not only on the error path, so a restart after the limit can't act late.
- **Calls to an outside system.** Save the intent before the call. When the result is unknown, resend with the same idempotency key until the other side reports a final result; a new key only after that. One failed attempt is not a failed operation.

## Data
- Let the database enforce invariants: unique, foreign key, not null and check constraints.
- A check followed by a write needs a transaction with a lock, or one conditional update. Say which and why.
- A status change includes the status it expects in the `where` (`where id = ? and status = ?`). Zero rows means someone else moved it first: reread, don't overwrite.
- Index for the queries that exist, including foreign keys used in joins. Avoid N+1 queries.
- Write changes in sets, one statement per kind of change, not one statement per row, unless the numbers are tiny.
- Paginate a list only when the stated numbers make it too long to return at once, which means more than a few hundred rows. Use a stable order.
- Parameterized queries only.

## Frontend
- Cover the loading, empty and error states.
- Keep server data in the data-fetching library, not copied into local state. Local state holds only what the user chose, such as an ID, and the details come from the query data.
- While new data loads, show the loading state rather than the previous request's data, unless a requirement needs it. Old data shown next to new parameters causes bugs that are hard to explain.
- Use semantic HTML, labels and keyboard access.

## Performance
Choose the right query and data structure from the start. Add caching, memoization or queues only for a measured or stated need. Otherwise mention them as a next step.

## Tests
- One test for each requirement and each listed edge case, named after the rule it proves. Nothing for behavior the spec doesn't name.
- Test behavior and business rules, not implementation details. Write each test as a scenario with concrete values, so the tests read as the answers to prediction questions.
- Wait for a condition, never for a fixed time. A test that starts a process fails with a clear message if the process exits or takes too long.
- Use a real database for constraints and transactions. Test simultaneous use only if the spec names it.
- Cover at least one failure path for each feature.
