# SwiftData

Sources (Apple Developer Documentation, Retrieved 2026-11-29.):
[Preserving your app's model data across launches](https://developer.apple.com/documentation/swiftdata/preserving-your-apps-model-data-across-launches),
[Model()](https://developer.apple.com/documentation/swiftdata/model()), [ModelContainer](https://developer.apple.com/documentation/swiftdata/modelcontainer),
[ModelContext](https://developer.apple.com/documentation/swiftdata/modelcontext),
[ModelConfiguration.isStoredInMemoryOnly](https://developer.apple.com/documentation/swiftdata/modelconfiguration/isstoredinmemoryonly),
[Predicate](https://developer.apple.com/documentation/foundation/predicate),
[VersionedSchema](https://developer.apple.com/documentation/swiftdata/versionedschema),
[SchemaMigrationPlan](https://developer.apple.com/documentation/swiftdata/schemamigrationplan),
[MigrationStage](https://developer.apple.com/documentation/swiftdata/migrationstage).

## Models

- `@Model` on a class adds `PersistentModel` and `Observable` conformance. All
  non-computed properties of supported types persist, including `Codable`
  value types.
- `@Attribute(.unique)` for unique values; `@Attribute(originalName:)` when
  renaming a stored property so existing data is kept.
- Relationships default to nullify on delete. Use
  `@Relationship(deleteRule: .cascade)` when children must go with the parent.
- `@Transient` for values that must not be written to disk.

## Container and context

- Attach `.modelContainer(for:)` at the top of the scene or view hierarchy so
  every view shares one container and `@Query` has a context.
- The environment `modelContext` is bound to the main actor and autosaves.
  Without an attached container, inserts throw.
- Insert the root of a new object graph; related models are inserted with it.
- Background work uses its own `ModelContext` (or a `@ModelActor`) created
  from the container. Pass `PersistentIdentifier` values across actors, not
  model instances.

## Queries

- `#Predicate<Model> { ... }` is converted at compile time and not run as
  Swift code. Only the operations Apple lists for `Predicate` (comparison,
  boolean logic, optionals, arithmetic, some sequence and string operations)
  are allowed. Capture values in local constants before the macro rather
  than calling methods on outside objects inside it.
- Use `@Query(filter:sort:)` in views and `FetchDescriptor` with
  `modelContext.fetch` elsewhere.

## Schema changes and migration

First versioned change on a shipped, never-versioned store: freezing it as
`SchemaV1` is itself a migration risk. Either adopt versioning with a test that
opens a real shipped-shape on-disk store under the plan, or make an additive
optional change under automatic lightweight migration with a frozen-shape reopen
test. Present that choice to the owner; never decide it silently.

1. Freeze the shipped models as `enum SchemaV1: VersionedSchema` with its
   `versionIdentifier` and `models`. Never edit a shipped version.
2. Add `SchemaV2` with the change. Keep current type names as typealiases to
   the latest version.
3. Add `enum MigrationPlan: SchemaMigrationPlan` listing `schemas` in order and
   `stages`: `.lightweight(fromVersion:toVersion:)` for additive or renamed
   (`originalName`) changes, `.custom(fromVersion:toVersion:willMigrate:didMigrate:)`
   when data must be transformed, such as deduplicating before adding
   `.unique`.
4. Create the container with
   `ModelContainer(for: Schema(versionedSchema: SchemaV2.self), migrationPlan: MigrationPlan.self, configurations: ...)`.
5. Test it: create an on-disk store with `SchemaV1` in a temporary directory,
   seed rows, reopen with the plan, and assert the migrated values. An
   in-memory store does not exercise migration.

## Previews and tests

- Use `ModelConfiguration(isStoredInMemoryOnly: true)` for previews and unit
  tests, with sample data inserted into that container. Preview data never
  touches the user's store.
- Keep sample-data builders in a Debug or test-only file; see
  [build-verify.md](build-verify.md#debug-only-qa-hooks).
