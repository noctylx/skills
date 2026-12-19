# Authentication system acceptance checklist

Run the checks that match the project's actual capabilities. Record why a check could not run and provide a repeatable alternative.

## Ingress and deployment

- [ ] Every private application has a deliberate public hostname and one authentication entry point.
- [ ] Origin ports listen only on localhost or an internal network and cannot be reached through a public IP and alternate port.
- [ ] HTTP, alternate hostnames, debug endpoints, and unexpected administration ports do not expose private content.
- [ ] HTTPS, Host, Origin, callback URLs, RP ID, and cookie scope agree.
- [ ] Configuration and secrets can be reproduced from a clean environment, and real secrets are absent from the repository.

## Login

- [ ] Same-device passkey login succeeds.
- [ ] Cross-device QR or device-code authorization succeeds.
- [ ] Phone push approval succeeds, or the missing capability is explicitly recorded.
- [ ] Opening the page directly on the phone uses the phone's passkey without requiring an unnecessary scan.
- [ ] Expired, denied, duplicated, altered, and rate-limited requests fail safely.
- [ ] The session identifier rotates after login and cookies have the intended security attributes.

## Devices and recovery

- [ ] The user can view, name, and revoke bound devices.
- [ ] Revoking a device invalidates related requests and sessions according to the design.
- [ ] At least one recovery path works without the current device.
- [ ] Recovery codes, backup factors, and re-enrollment material do not appear in logs or browser history.

## Application authorization

- [ ] Unauthenticated users cannot reach private applications.
- [ ] Users and groups receive the intended application access.
- [ ] Application backends enforce fine-grained permission checks for writes, deletes, exports, and administration.
- [ ] Forwarded identity claims come from the trusted authentication layer, and applications do not trust client-supplied headers with the same names.

## Operations and audit

- [ ] Login, denial, recovery, device revocation, and administrator actions create audit records.
- [ ] Login, push, QR redemption, device-code, and recovery endpoints are rate-limited.
- [ ] Logs, analytics, and error pages do not contain passwords, tokens, QR contents, or complete recovery material.
- [ ] Identity data, device records, and revocation state survive restart and upgrade as designed.
- [ ] Known unverified behavior appears in the delivery notes with a next acceptance method.
