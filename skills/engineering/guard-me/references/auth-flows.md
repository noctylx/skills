# Authentication flow constraints

Read this reference when designing or implementing a concrete login flow. It describes behavior and security properties rather than product-specific configuration. Check the selected product's current documentation for exact fields and supported features.

## Same-device passkey login

1. The browser requests a fresh challenge from the identity service.
2. The browser performs a WebAuthn assertion with the passkey scoped to the current RP ID.
3. The server verifies the challenge, origin, RP ID, credential, public-key signature, authenticator data, and user state.
4. The server rotates the session identifier, sets a secure cookie, and records the device and audit event.

Use this path when the page is already open on the user's phone or computer. It avoids QR and does not depend on an approval request on another device.

## Cross-device QR or device-code authorization

1. The browser creates a short-lived authorization request with a random challenge, target application, browser binding, expiry, and one-time state.
2. The page displays a QR code and a short user code. It also displays a matching code that the approving device can show.
3. The phone opens the verification page or the user enters the code manually.
4. The verification page shows the target application, browser, device, time, and matching code.
5. The user authenticates with a registered passkey and explicitly approves the request.
6. The server marks the request as approved and consumes it once. The browser receives the result through server-sent events, WebSocket, or short polling and redeems its own session.

The QR or user code identifies a pending request. It does not represent a login session by itself. The browser stays unauthenticated after expiry, denial, duplicate redemption, target changes, or binding mismatches.

For a standards-based device flow, use the concepts from OAuth 2.0 Device Authorization Grant. Keep the device code private, rate-limit user-code attempts, display the user code for matching, and give the user an explicit approve or deny choice.

## Phone push approval

Push approval requires a mobile device already bound to the account. The push wakes the user. A protected app or PWA produces the authorization result.

1. The browser creates a one-time login request.
2. The server binds the request to the user, target application, browser session, random challenge, creation time, and expiry.
3. The server sends a push notification without long-lived secrets.
4. The app displays the request details and matching-code choices.
5. The user confirms with a passkey, device unlock, or a device-bound key.
6. The server verifies the device binding, approval signature or re-authentication result, challenge, request state, and expiry.
7. The server consumes the request once. The browser redeems its own session cookie.

If device-key signing is unavailable, require fresh passkey authentication inside the mobile app and bind the approval to short-lived server state. A bare, unverifiable “Allow” action does not provide a strong approval signal for a public login endpoint.

## Recovery

A recovery path should meet all of these conditions:

- It does not rely on the revoked device or an expired session.
- It uses a separate strong factor, such as a second passkey, TOTP, one-time recovery code, or a deliberately maintained offline recovery process.
- Recovery codes are displayed once and stored only as hashes.
- Recovery and device re-enrollment create audit events and invalidate high-risk old sessions.

## Authorization boundary

Authentication answers who the user is. Every application still checks users, groups, scopes, ownership, and the requested operation on the server. A reverse proxy can block unauthenticated requests. It does not replace application checks for writes, deletes, exports, administration, or resource ownership.
