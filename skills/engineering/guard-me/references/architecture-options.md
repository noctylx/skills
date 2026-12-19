# Architecture and login options

Read this reference when the user's deployment, ownership, or login requirements need a route decision.

## Feasibility verdict

The overall approach is feasible and broadly reusable:

- WebAuthn and passkeys provide standards-based user authentication with a server-generated challenge and a domain-scoped relying-party identifier.
- OpenID Connect provides a reusable identity layer for applications that can act as clients.
- A reverse proxy or forward-auth layer can apply identity-aware access policies to applications that do not have their own login system.
- OAuth 2.0 Device Authorization Grant provides a standard shape for a secondary-device flow with a verification URI, a user code, expiry, explicit approval, and polling.
- Mobile push approval remains an application feature. It requires a bound device, a notification delivery channel, and a protected action in a mobile client or PWA.

This makes the architecture suitable for many personal services. The exact product combination is a deployment choice. Verify current product support before relying on a specific passkey, push, tunnel, WebSocket, or group-policy feature.

## Route by scenario

| Scenario | Recommended route | Primary login | Cross-device path | Main trade-off |
| --- | --- | --- | --- | --- |
| One owner, one private tool, low maintenance | Managed edge access | Provider login or passkey through the provider | Provider-supported device or QR flow | Depends on the provider and its control plane |
| Several private tools, independent identity control | Self-hosted OIDC provider plus reverse proxy | Passkey at the identity provider | Device code or QR, with optional mobile client | More deployment and upgrade responsibility |
| One application with detailed resource permissions | Application-owned session and authorization, optionally federated to OIDC | Passkey or OIDC | App-specific device flow if needed | More code in the application |
| Public website with a private admin area | Keep public routes public and protect admin paths | Passkey or OIDC for administration | Device code or QR for another browser | Requires precise path and cache rules |
| Phone itself opens the private page | Direct WebAuthn passkey | Face ID, fingerprint, or device unlock | None required | Requires a correctly configured secure origin |
| Computer login should be approved from a phone | Bound mobile client or PWA | Passkey on the phone | Push approval | Requires mobile delivery and client maintenance |
| Login device has limited input | Device Authorization Grant | Authentication on a second device | QR plus user code or manual code | Requires expiry, rate limits, and user-code matching |
| Services are reachable only by trusted devices or a private network | VPN or zero-trust network access | Network identity plus application auth where needed | Provider-specific | Reduces public exposure and may add client setup |

## Default selection

For a personal collection of private Web tools, start with a central OIDC identity service and a reverse proxy when self-hosting is required. Use a managed edge access layer when low maintenance and provider dependency are acceptable. Put public content and private administration on separate routes or hostnames.

Use passkeys as the primary interactive authentication method. Add device-code or QR authorization for cross-device access. Add push approval only when the user values the experience enough to justify a mobile client and a push delivery dependency.

Keep TOTP or recovery codes as a recovery path. Treat recovery as a separate high-risk workflow with rate limits, audit events, and session invalidation.

## Important boundary

An identity gateway can decide whether a user may enter an application. It cannot safely infer whether the user may delete a specific record, export data, edit a deployment, or call a privileged API. Those decisions belong to the application backend or a dedicated authorization service.

## Useful standards and official documentation

- [Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/)
- [Google Passkeys developer guide](https://developers.google.com/identity/passkeys/developer-guides)
- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html)
- [OAuth 2.0 Device Authorization Grant](https://www.rfc-editor.org/rfc/rfc8628.html)
- [Best Current Practice for Security of Cross-Device Flows](https://www.rfc-editor.org/rfc/rfc10027.html)
- [Cloudflare self-hosted application access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/)
