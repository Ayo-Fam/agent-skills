# SwiftUI state and views

Sources (Apple Developer Documentation, Retrieved 2026-11-29.):
[Migrating from ObservableObject to the Observable macro](https://developer.apple.com/documentation/swiftui/migrating-from-the-observable-object-protocol-to-the-observable-macro),
[State](https://developer.apple.com/documentation/swiftui/state), [Bindable](https://developer.apple.com/documentation/swiftui/bindable),
[Environment](https://developer.apple.com/documentation/swiftui/environment),
[Understanding and improving SwiftUI performance](https://developer.apple.com/documentation/xcode/understanding-and-improving-swiftui-performance).

## Model types

- New model types use `@Observable` (iOS 17, macOS 14 and later). Drop
  `@Published`; every accessible stored property is tracked. Mark properties
  an observer must not track with `@ObservationIgnored`.
- SwiftUI then updates a view only when a property its `body` reads changes.
  An `ObservableObject` updates on any published change, so migrating can
  change update timing; recheck screens that relied on it.
- Migration can be incremental: `@StateObject` and `@EnvironmentObject` still
  accept `@Observable` types. Finish by replacing `@StateObject` with
  `@State`, `.environmentObject(x)` with `.environment(x)`, and
  `@EnvironmentObject` with `@Environment(Type.self)`. Keep
  `ObservableObject` only where the deployment target is below those OS
  versions.

## Property wrappers

| Need | Use |
|---|---|
| Value or `@Observable` object owned by this view | `@State private var`, in the highest view that needs it |
| Child reads an observable object | plain `let`/`var` property; no wrapper |
| Child needs `$model.field` bindings | `@Bindable var model` |
| Child writes a parent value type | `@Binding` |
| App-wide object or system value | `.environment(object)` and `@Environment(Type.self)`, or `@Environment(\.key)` |

- Declare `@State` private; a memberwise initializer that sets it conflicts
  with SwiftUI's storage.
- Storing an `ObservableObject` in `@State` only updates on reference changes.
  Use `@StateObject` for that legacy type.
- Apple notes that from Xcode 27, `@State` is implemented by the `State()`
  macro; usage syntax is unchanged.

## Keep `body` cheap

- A `@State` default value is created every time SwiftUI initializes the view.
  Create expensive objects, network calls or file access in `.task`, which
  runs once when the view appears.
- Expensive calculations in `body` cause long view updates and hitches.
  Compute asynchronously, cache the result in state and read the cache in
  `body`. No fetching, sorting large collections, date formatting in loops,
  or image decoding inside `body`.
- Profile with the SwiftUI template in Instruments (Product > Profile) to find
  long body updates and frequent update groups before optimizing. See
  [build-verify.md](build-verify.md#performance).
