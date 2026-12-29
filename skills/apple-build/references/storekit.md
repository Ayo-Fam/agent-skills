# StoreKit 2

Sources (Apple Developer Documentation, Retrieved 2026-11-29.):
[Product.products(for:)](https://developer.apple.com/documentation/storekit/product/products(for:)),
[PurchaseAction](https://developer.apple.com/documentation/storekit/purchaseaction),
[purchase(options:)](https://developer.apple.com/documentation/storekit/product/purchase(options:)),
[Product.PurchaseResult](https://developer.apple.com/documentation/storekit/product/purchaseresult),
[Transaction.updates](https://developer.apple.com/documentation/storekit/transaction/updates),
[Transaction.currentEntitlements](https://developer.apple.com/documentation/storekit/transaction/currententitlements),
[Transaction.unfinished](https://developer.apple.com/documentation/storekit/transaction/unfinished),
[finish()](https://developer.apple.com/documentation/storekit/transaction/finish()),
[SubscriptionInfo.status](https://developer.apple.com/documentation/storekit/product/subscriptioninfo/status-swift.property),
[Setting up StoreKit Testing in Xcode](https://developer.apple.com/documentation/xcode/setting-up-storekit-testing-in-xcode),
[StoreKitTest](https://developer.apple.com/documentation/storekittest).

## Store service shape

One `@MainActor @Observable` store type owns products and entitlement state.
Views read it; they do not call StoreKit directly.

1. **Listen at launch.** Start a `Task` iterating `Transaction.updates` when
   the store is created at app launch, and cancel it on deinit. Unfinished
   transactions arrive there once, right after launch; without the listener
   they are missed. `updates` also carries Ask to Buy approvals, offer codes,
   App Store purchases and other devices' purchases.
2. **Load products.** `try await Product.products(for: ids)` in one request.
   Invalid or unknown identifiers are silently dropped, so compare the result
   count with the requested ids and log the missing ones.
3. **Purchase.** In SwiftUI read `@Environment(\.purchase)` and call it
   (`PurchaseAction`); use `product.purchase(options:)` for watchOS or
   macOS-only code, or let `ProductView`/`StoreView`/`SubscriptionStoreView`
   handle it. Handle every `PurchaseResult`: `.success` (verify),
   `.userCancelled` (no error), `.pending` (Ask to Buy or approval; the result
   arrives later through `updates`).
4. **Verify, deliver, finish.** Unwrap `VerificationResult`; act only on
   `.verified`. Grant or revoke access, then call `await transaction.finish()`.
   For downloadable content, finish only after delivery.
5. **Derive entitlements.** On launch, after each update and on foreground,
   rebuild access by iterating `Transaction.currentEntitlements`. It holds
   non-consumables, active or grace-period auto-renewable subscriptions and
   non-renewing subscriptions; refunded or revoked products and consumables
   are absent. Respect `revocationDate`, `expirationDate` and `isUpgraded`.
   For subscription groups, grant the highest level whose
   `SubscriptionInfo.status` state is `.subscribed`.

Do not cache "isPro" as the source of truth in `UserDefaults`; at most cache
the last derived value for first-frame UI and replace it from entitlements.

## Local testing

- Add a `.storekit` configuration file (local, or synced from App Store
  Connect) and select it in the scheme's Run options. StoreKit APIs then use
  local data without App Store servers.
- Automate purchase, renewal, refund and Ask to Buy cases with `SKTestSession`
  from `StoreKitTest` in unit tests.
- Physical devices on iOS 16 and later need Developer Mode for StoreKit
  Testing in Xcode. Sandbox and production purchases are separate
  environments this skill does not verify.
