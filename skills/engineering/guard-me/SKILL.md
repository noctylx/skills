---
name: guard-me
description: Design and build a usable authentication and access-control system for personal websites, private tools, and self-hosted services.
---

# Guard Me

Help the user expose one or more personal Web services safely and deliver a deployable authentication, authorization, session, device, recovery, and verification setup.

## Feasibility and scope

This workflow is suitable for personal websites, administration panels, internal tools, and self-hosted services. The general architecture is interoperable and reusable when it is built around HTTPS, WebAuthn or passkeys, OpenID Connect, and an identity-aware reverse proxy.

Treat the login experiences as separate capabilities:

- **Passkey login** is the portable baseline. It works on the same device with Face ID, fingerprint, Touch ID, or device unlock, and can also support cross-device authentication through browser and operating-system flows.
- **QR and device-code login** are cross-device authorization flows. They can be implemented with short-lived requests, a verification page, a user code, and a polling or server-sent event channel.
- **Push approval** is an optional extension. It requires a bound mobile app or PWA, a push delivery channel, and a protected approval action. An identity provider that supports passkeys or OIDC does not automatically provide push approval.
- **OIDC and reverse-proxy protection** are the reusable integration layer for multiple applications. They authenticate the user and convey identity claims. Each application still owns business-level authorization.

The default design for an individual owner is a domain with HTTPS, one public ingress, a central identity provider, a reverse proxy or forward-auth layer, passkeys as the primary login, device code or QR as a cross-device fallback, and a recovery factor. Add push approval only when the user explicitly needs it and the selected product or a new mobile client can support it.

Read [references/architecture-options.md](references/architecture-options.md) when choosing among deployment and login options. Read [references/auth-flows.md](references/auth-flows.md) when designing a concrete authentication flow. Read [references/acceptance-checklist.md](references/acceptance-checklist.md) when verifying a deployment.

## When to use this skill

Use this skill when the user wants to protect a personal website, an administration panel, an internal tool, or several self-hosted services behind a shared identity and access-control system.

Keep the work at the design level when the user asks for research, comparison, or a prototype. Modify files, install software, or deploy services only when the user authorizes that work.

## Ask once, then proceed

At the first invocation, combine the questions below into one short intake. Reuse information already present in the conversation or repository. Ask only for missing information that would change the architecture.

- Which services need protection, and how are they started, hosted, and reached today?
- Is there already a domain, HTTPS termination, reverse proxy, tunnel, VPN, or identity provider?
- Who needs access, and which roles or groups are required?
- Which login experiences matter most? Consider same-device passkeys, phone approval, QR, device code, TOTP, and recovery keys.
- Are managed dependencies such as Cloudflare or a hosted identity provider acceptable, or must the identity system be self-hosted?
- Does the user want an architecture and configuration, or a working change in the current project?

If the user has no preference, choose the smallest architecture that covers the stated services. Use a managed edge access layer for a small number of private tools when external control-plane dependency is acceptable. Use a self-hosted OIDC identity provider and a reverse proxy when multiple services, device management, or independent identity control matter. Use application-owned sessions and authorization when one application needs detailed business permissions.

After the intake, choose one primary route and record the decision. Resolve implementation details with safe defaults instead of repeatedly asking about optional preferences. State those defaults in the final delivery.

## Choose the route

Select the route that matches the user's constraints.

### Managed edge access

Use this for a few private services when the user already uses a managed edge provider and wants low maintenance. The edge layer authenticates users, applies allow policies, manages sessions, and forwards allowed traffic to an origin or tunnel.

Verify the provider's current identity-provider, session, application-token, WebSocket, path-override, and tunnel behavior before generating configuration. Keep sensitive origin ports private.

### Self-hosted unified identity

Use this for several services, self-hosting requirements, device management, reusable groups, or an independent identity boundary. Put an OIDC provider behind HTTPS and connect each private service through a reverse proxy, forward-auth middleware, or an OIDC client.

Keep user and group authorization at the identity gateway where it is application-wide. Keep write, delete, export, and administrator authorization in the application backend.

### Application-owned authentication

Use this when one application needs detailed business permissions, API tokens, resource ownership, or a domain-specific authorization model. Reuse a standards-based identity provider when possible, and keep application sessions and authorization checks in the backend.

Do not protect only the front-end route. Apply the same authorization rules to API, upload, WebSocket, background, and export endpoints.

### Phone approval without scanning

When the user wants to approve a computer login in a mobile app, distinguish the following paths:

- If the page is already open on the phone, use the phone's own passkey flow.
- If the login starts on another device and the user can use a second browser, use a device-code or QR flow with an explicit approval page and user-code matching.
- If the user wants a notification that opens a mobile app, verify that the selected provider has real push authentication. Otherwise design a mobile PWA or native client with a push channel and a passkey or device-key protected approval.

Do not describe a generic notification, email link, or unverified “Allow” button as push authentication.

## Execution workflow

### 1. Inventory services and entry points

- Find startup commands, ports, domains, environment variables, container files, proxy configuration, data directories, and existing authentication code.
- Classify public content, authenticated content, administrator operations, and sensitive APIs.
- Find origin ports, debug endpoints, static administration pages, health checks, WebSocket routes, callbacks, and alternate hostnames that could bypass the intended gate.
- Preserve the meaning of existing uncommitted changes and avoid unrelated formatting.

### 2. Define trust boundaries

Expose one deliberate HTTPS ingress by default. Keep applications, identity services, databases, and administration ports on localhost or an internal network. Prevent access through a public IP and an alternate port.

Define the following for every application:

- Public hostname and upstream address.
- Public or private status.
- Allowed users and groups.
- Whether application-level read, write, delete, export, or administrator roles are required.
- Which identity claims the gateway passes to the upstream.
- Session lifetime, idle timeout, revocation behavior, and audit events.

Passkeys require a secure origin and a stable RP ID based on a domain. Keep the proxy Host, Origin, callback URLs, RP ID, and cookie scope consistent. Do not design the passkey system around a bare public IP as the only identity origin.

### 3. Design the login and recovery paths

Provide at least one primary login path and one recovery path:

- Prefer a system passkey on the same device.
- Provide a device-code or QR cross-device path when the user needs to authorize another browser.
- Provide a phone approval path only when a bound app or PWA can verify the request.
- Bind every cross-device or push request to the initiating browser, target application, creation time, expiry, random challenge, and one-time state.
- Show the target application, browser, device, time, and a matching code before approval.
- Protect approval with a passkey, device unlock, or a device-bound key.
- Give QR codes, device codes, and authorization requests short lifetimes, single-use semantics, attempt limits, and revocation.
- Keep at least two recovery choices, such as a second passkey and TOTP recovery codes.

QR codes should carry only a short-lived random request reference. Never put a secret, private key, session cookie, long-lived token, or reusable authorization code in a QR code. After approval, let the browser create or redeem its own secure session.

### 4. Implement or configure the system

- Write reproducible identity-provider, reverse-proxy, upstream, storage, and environment configuration.
- Keep secrets in environment variables or secret files. Never commit real secrets or place them in logs, screenshots, QR codes, or the final response.
- Provide a clear first-user enrollment and administrator bootstrap path. Avoid hidden default credentials.
- Integrate existing applications through OIDC, forward auth, or a reverse proxy before changing application login code.
- Use `Secure`, `HttpOnly`, and appropriate `SameSite` cookie settings. Rotate the session identifier after login. Support session invalidation after logout, credential changes, device revocation, and high-risk actions.
- Add rate limits, CSRF protection, replay protection, and audit events to login, approval, device-code redemption, recovery, and administration endpoints.
- For push approval, verify the device binding, request state, challenge, signature or re-authentication result, and expiry on the server. Treat a push notification as a prompt, not as proof.
- Expose WebSocket, upload, callback, and cross-origin behavior only where the application needs it, with exact origin and path rules.

### 5. Verify usability and bypass resistance

Before delivery, verify:

- First-device passkey login, cross-device login, phone-in-browser login, and recovery.
- Expired, rejected, duplicated, altered, revoked, and rate-limited requests.
- Denied users, denied groups, and revoked devices cannot access private applications.
- Direct origin ports, alternate hostnames, HTTP entry points, debug endpoints, and cached private content do not bypass authentication.
- Proxied `Origin`, `Host`, callback URLs, cookies, WebSockets, and forwarded identity claims behave as intended.
- Restarting the system preserves identity data, device records, and revocation state.
- Logs do not reveal passwords, tokens, QR contents, or complete recovery material.

If real mobile push or biometric testing is unavailable, mark that part as unverified and provide repeatable API, browser, or manual acceptance steps for it.

## Delivery

Deliver the artifacts needed for the user's requested scope. A complete implementation usually includes:

- The selected route and component boundaries.
- Runnable deployment files, environment templates, and startup instructions.
- Identity-provider, reverse-proxy, and application integration configuration.
- First-user enrollment, device management, recovery, and revocation procedures.
- Acceptance results for primary login, cross-device login, failure cases, and bypass checks.
- Known limits, unverified behavior, and decisions that the user still needs to make.

If the user authorizes changes to the current project, continue through configuration, code, tests, and local verification until the stated completion condition is met. Do not stop at a product list or an architecture diagram.
