# Swift 6 concurrency

Sources (Retrieved 2026-11-29.):
[Swift 6 migration guide - Data race safety](https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/dataracesafety),
[Common compiler errors](https://www.swift.org/migration/documentation/swift-6-concurrency-migration-guide/commonproblems),
[Migration guide overview](https://www.swift.org/migration/documentation/migrationguide/),
[Sendable](https://developer.apple.com/documentation/swift/sendable),
[Task.checkCancellation()](https://developer.apple.com/documentation/swift/task/checkcancellation()),
[Task.isCancelled](https://developer.apple.com/documentation/swift/task/iscancelled-swift.type.property),
[Xcode build settings reference](https://developer.apple.com/documentation/xcode/build-settings-reference),
[SE-0461 nonisolated async on the caller's actor](https://github.com/swiftlang/swift-evolution/blob/main/proposals/0461-async-function-isolation.md),
[View.task(id:)](https://developer.apple.com/documentation/swiftui/view/task(id:name:priority:file:line:_:)).

## Check the mode first

- The Swift 6 language mode is opt-in per target (`SWIFT_VERSION`). In it,
  `SWIFT_STRICT_CONCURRENCY` is always complete and data-race diagnostics are
  errors. In Swift 5 mode, `complete` gives the same checks as warnings.
- `SWIFT_DEFAULT_ACTOR_ISOLATION = MainActor` infers `@MainActor` for
  unannotated code. `SWIFT_APPROACHABLE_CONCURRENCY` turns on several upcoming
  features, including `NonisolatedNonsendingByDefault`. Read both before
  adding annotations; they change what a plain declaration means.

## Rules

- View models and other UI-facing `@Observable` types are `@MainActor`.
  Heavy work moves to an actor or a `@concurrent` async function, and only
  results come back. With `NonisolatedNonsendingByDefault` on (Swift 6.2,
  SE-0461), a plain `nonisolated` async function runs on the caller's actor,
  so it no longer leaves the main actor.
- A `Task { }` created in a `@MainActor` context inherits that isolation.
  It does not move work off the main thread.
- Make values crossing isolation boundaries `Sendable`: value types, final
  classes with immutable storage, or actors. `Sendable` conformance goes in
  the type's own file.
- `@unchecked Sendable` and `nonisolated(unsafe)` disable checks. Use them
  only when a lock or queue guards every access, and say which.
- Prefer `let` or `@MainActor` isolation for global and static mutable state.
- Fix the reported isolation problem; do not silence it with
  `@preconcurrency` or `MainActor.assumeIsolated` unless the guarantee is
  documented by the API being called.

## Cancellation

- Long loops and multi-step async work call `try Task.checkCancellation()`
  (throws `CancellationError`) or check `Task.isCancelled` between steps.
  Cancellation is cooperative; nothing stops the work otherwise.
- Prefer `.task { }` and `.task(id:)` in views: SwiftUI cancels the task
  when the view is removed or changes identity, and `task(id:)` restarts it
  when the id changes. Store and cancel any
  unstructured `Task` you create yourself.
- Treat `CancellationError` as a normal exit, not a user-facing error.
