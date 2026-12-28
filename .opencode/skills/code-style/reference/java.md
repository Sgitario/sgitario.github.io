# Java best practices

Target modern Java (17 LTS minimum; 21/25 idioms where relevant). Base style:
Google Java Style — 2-space indent, no star imports, braces where required,
one top-level class per file.

## Layout and naming

- Packages lowercase; classes `PascalCase`; members `camelCase`; constants
  `UPPER_SNAKE_CASE`.
- Keep methods short and single-purpose; extract when a method needs a
  comment to explain what it does.
- Imports: explicit, grouped (static first, then java, then third party, then
  your own); remove unused imports.

## Modern idioms

- Prefer **records** for immutable data carriers; **sealed** interfaces for
  closed hierarchies; **pattern matching** for `instanceof` and `switch`.
- `var` only when the type is obvious from the right-hand side.
- Return `Optional<T>` for potentially absent API results — never return `null`
  collections (use `List.of()` and friends).
- Streams for transformation, plain loops when a pipeline hurts readability.
- Text blocks (`"""`) for multi-line strings.
- Prefer `java.time` over `java.util.Date`/`Calendar`, always with an explicit
  zone for anything wall-clock related.

## Errors and resources

- Exceptions for exceptional cases, not control flow.
- Catch the **specific** exception; never swallow silently; when rethrowing,
  preserve the cause: `throw new IllegalStateException("context", cause)`.
- Try-with-resources for anything `AutoCloseable`.
- Validate inputs early (`Objects.requireNonNull`, explicit checks) with
  actionable messages.

## Testing

- JUnit 5 + AssertJ; test behavior, not implementation details.
- One concept per test; descriptive names (`rejectsExpiredToken`,
  `shouldReturnEmptyWhenMissing`).
- Prefer fakes or stubs over heavy mocking; mock at architectural boundaries
  (clock, gateways, repositories).

## Building

- Maven standard layout (`src/main/java`, `src/test/java`) unless the repo
  says otherwise; pin dependency versions explicitly.
- Run `mvn -q verify` (or `./gradlew build`) before proposing changes; report
  the result in the PR body.
