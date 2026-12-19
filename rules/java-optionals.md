# Java Optional rules

When Java code you write looks something up in a collection and may find nothing:

- A lookup method whose return type you choose returns `Optional<T>` (a primitive `Optional` for
  a primitive result), or the finished result with its fallback. It doesn't return `null` for
  "not found", and no `null` or magic value stands in for "no match". Keep a return contract that
  is set elsewhere, such as an existing method or one you override.
- Write the lookup as `stream().filter(...)` that ends in `findAny()` when at most one element can
  match or any match would do. End it in `findFirst()` only when the first match of an ordered
  source must win.

Use the `java-optionals` skill for everything else about `Optional`. In a review, explain the
Java behavior behind a finding; don't cite these rules, the skill, a checklist, or a scan as its
reason.
