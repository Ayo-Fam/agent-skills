---
name: apple-build
description: "Build, change or debug native SwiftUI iOS/macOS apps (SwiftData, concurrency, StoreKit, xcodebuild). Not test triage alone. Use it over plugin build skills unless one is named."
argument-hint: "[project path or feature]"
---

# Apple build

Implement native SwiftUI work in the project's existing structure and prove it
with a command-line build and test run. Rules come from Apple and swift.org
documentation; each reference file cites its sources.

## Before changing code

1. Check the toolchain: `xcodebuild -version` and `xcode-select -p`. No Xcode
   means no build claim; report the missing tool and stop at reviewed code.
2. Read the project: `xcodebuild -list`, deployment targets, `SWIFT_VERSION`,
   `SWIFT_STRICT_CONCURRENCY` and `SWIFT_DEFAULT_ACTOR_ISOLATION`
   (`-showBuildSettings`). Follow the patterns and minimum OS already in use.
3. Run the existing build once before editing so new failures are yours.
4. Pure test-failure triage goes to a test-triage skill;
   come back here only when a fix is authorized.

## Steps

Load the reference for the area you touch:

- State and views - [references/swiftui-state.md](references/swiftui-state.md):
  `@Observable` models, `@State`, `@Bindable`, `@Environment`, no work in
  `body`.
- Persistence - [references/swiftdata.md](references/swiftdata.md): `@Model`,
  container and context, `#Predicate`, `VersionedSchema` and
  `SchemaMigrationPlan`, in-memory preview and test containers.
- Concurrency - [references/concurrency.md](references/concurrency.md):
  isolation, `Sendable`, `@MainActor` view models, cancellation.
- Purchases - [references/storekit.md](references/storekit.md): products,
  purchase, `Transaction.updates`, entitlements, `finish()`, local testing.
- Build, run, performance and QA hooks -
  [references/build-verify.md](references/build-verify.md).

Then:

1. Make the smallest change that meets the request. A stored model change
   ships with a new schema version and migration stage, never an edit to
   the shipped schema. If the shipped store was never versioned, freezing it
   as SchemaV1 is itself a migration risk: present the owner both options
   ([swiftdata.md](references/swiftdata.md#schema-changes-and-migration)) and
   never decide it silently.
2. Fix concurrency diagnostics by isolating or making types `Sendable`;
   `@unchecked Sendable` and `nonisolated(unsafe)` need a named lock or
   queue that guards every access, stated in a comment.
3. Purchase code finishes only verified transactions after delivering the
   content, and derives access from current entitlements, not a stored flag.
4. QA shortcuts (grant Pro, seed sample data) live behind `#if DEBUG` and are
   absent from Release builds.

## Output

- The code change, plus any new schema version, migration stage or
  `.storekit` configuration file it needs.
- The exact build and test commands run, with destination and result.
- For UI changes, a simulator screenshot path when one was taken.
- What was not verified: device, sandbox or production App Store, Instruments
  traces not recorded, OS versions not run.

## Verify

- `xcodebuild -scheme <S> -destination '<specifier>' build test` exits 0, using a
  destination chosen from `-showdestinations` output (`platform=macOS` for Mac
  targets). Quote the full command, unelided, with its exit code.
- A scratch package or harness run proves only that code. Building the app
  target is still required before claiming the app builds; if it was not run,
  say so under what was not verified.
- New logic has a test: migration from the previous schema version with a
  seeded store; entitlement mapping with a StoreKit configuration file or
  `SKTestSession`.
- A Release build (`-configuration Release`) still compiles, and its
  `SWIFT_ACTIVE_COMPILATION_CONDITIONS` does not contain `DEBUG`.
- Read the compiler warnings in the log; new concurrency warnings are
  failures in Swift 6 mode and work items in Swift 5 mode.

## Constraints

- Nothing here verifies behaviour on a physical device, in the App Store
  sandbox or in production. Simulator and StoreKit Testing in Xcode results
  are labelled as such.
- Do not change bundle IDs, signing, entitlements, product identifiers or App
  Store Connect settings unless asked; they change shipping and billing.
- Do not raise the deployment target or switch the Swift language mode as a
  side effect; propose it with its cost.
- No account credentials, signing keys or receipt payloads in code, logs or
  reports.
- Uploading, TestFlight and App Store submission are release work outside this
  skill.
