# Build, run and verify

Sources (Retrieved 2026-11-29.):
[Running tests and interpreting results](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results),
[TN2339: Building from the Command Line with Xcode FAQ](https://developer.apple.com/library/archive/technotes/tn2339/_index.html),
[Xcode build settings reference](https://developer.apple.com/documentation/xcode/build-settings-reference),
[Understanding hitches in your app](https://developer.apple.com/documentation/xcode/understanding-hitches-in-your-app),
[Understanding hangs in your app](https://developer.apple.com/documentation/xcode/understanding-hangs-in-your-app),
[Understanding and improving SwiftUI performance](https://developer.apple.com/documentation/xcode/understanding-and-improving-swiftui-performance),
[CGImageSourceCreateThumbnailAtIndex](https://developer.apple.com/documentation/imageio/cgimagesourcecreatethumbnailatindex(_:_:_:)),
[kCGImageSourceThumbnailMaxPixelSize](https://developer.apple.com/documentation/imageio/kcgimagesourcethumbnailmaxpixelsize).
`simctl` has no web reference; use `xcrun simctl help <subcommand>` on the host.

## Toolchain check

```sh
xcodebuild -version
xcode-select -p
xcrun simctl list devices available
```

If `xcodebuild` is missing or points at Command Line Tools only, iOS builds
cannot run. Report it; do not claim a build.

## Build and test loop

```sh
xcodebuild -list -project App.xcodeproj            # or -workspace App.xcworkspace
xcodebuild -scheme App -showdestinations
xcodebuild -scheme App \
  -destination 'platform=iOS Simulator,name=<device from the list>' \
  -resultBundlePath build/App.xcresult build test
xcodebuild -scheme App -destination 'platform=macOS' build test   # Mac targets
```

- Use a device name or `id=<UDID>` that `-showdestinations` printed on this
  host; names and OS versions differ between machines and Xcode releases.
  `simctl list` is not the source of record for the destination.
- Report the full `xcodebuild ... build test` command exactly as run (no `…`
  or shortened UDIDs) and its exit code.
- A scratch Swift package that copies the changed code is useful for fast
  iteration but does not build the app target. Before saying the app builds,
  run the app scheme; with no app project available, report the app build as
  not run.
- Narrow with `-only-testing:Target/Suite/test` while iterating, then run the
  scheme's full test plan before reporting.
- Test failures that need diagnosis go to a test-triage
  skill.

## Simulator run and screenshot

```sh
xcrun simctl boot <UDID>
xcrun simctl install <UDID> <path/to/App.app>       # from the build products dir
xcrun simctl launch <UDID> <bundle.id>
xcrun simctl io <UDID> screenshot <scratch>/screen.png
xcrun simctl shutdown <UDID>                         # if you booted it
```

Find `App.app` with `-showBuildSettings` (`BUILT_PRODUCTS_DIR`). Shut down
simulators you booted and remove scratch output when done.

Run tests on a dedicated simulator you create (`xcrun simctl create`) and
delete afterwards, or first prove exclusive use of the target UDID
(`xcrun simctl spawn <UDID> launchctl list | grep xctrunner` returns nothing).
Never run on a project's pinned simulator while another lane may use it; record
which applied.

## Performance

- Profile before optimizing: Product > Profile with the SwiftUI template, or
  Time Profiler, Hangs and Hitches instruments. Name the view and update that
  is slow.
- Apple's Xcode Organizer hitch-rate bands are: at or below 10 ms/s good, at
  or below 25 ms/s warning, at or below 50 ms/s critical, above 50 ms/s
  immediate attention. They describe field metrics, not a single local run.
- Main-thread work causes both hangs and commit hitches; move it off the main
  actor (see [concurrency.md](concurrency.md)).
- Downsample large images before display with
  `CGImageSourceCreateThumbnailAtIndex`, setting
  `kCGImageSourceThumbnailMaxPixelSize` to the display size in pixels and
  `kCGImageSourceCreateThumbnailFromImageAlways`. Without the max size the
  thumbnail can be as large as the source. Decode off the main actor.

## Debug-only QA hooks

```swift
#if DEBUG
enum QAHooks {
    static var forcePro: Bool { ProcessInfo.processInfo.arguments.contains("-qa-force-pro") }
    static func seedSampleData(into context: ModelContext) { /* insert fixtures */ }
}
#endif
```

- Every call site is also inside `#if DEBUG`, so Release builds fail to
  compile if a reference leaks.
- A forced-Pro hook overrides the UI's derived state only; it never writes a
  fake transaction or persistent flag.
- Pass launch arguments from the scheme or `xcrun simctl launch <UDID> <id> -qa-force-pro`.
- Check that Release excludes them:
  `xcodebuild -scheme App -configuration Release -showBuildSettings | grep SWIFT_ACTIVE_COMPILATION_CONDITIONS`
  must not list `DEBUG`, and a Release build must succeed.
