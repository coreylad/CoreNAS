# Security policy

## Supported versions

CoreNAS is pre-alpha. There are no supported production releases yet. Published
ISO artifacts remain pre-alpha and are validation releases, not a promise of
safe installation on arbitrary hardware.

## Reporting a vulnerability

Please **do not** open a public issue for a security problem.

Use GitHub's private vulnerability reporting:

1. Open the repository's **Security** tab.
2. Choose **Report a vulnerability**.
3. Include the affected component, reproduction, and impact.

If private reporting is unavailable, contact the maintainers through the
repository profile and ask for a private channel. Do not include exploit
details in a public message.

## Scope

Security-sensitive areas include:

- Gateway authentication, bootstrap, session handling, and cookie policy.
- Local configuration and hashed bootstrap-token storage.
- Any future operation that can delete, overwrite, or import data.
- Command execution, path traversal, and file serving.
- Dependency, Debian image, and GitHub Actions supply chain.
- Optional TrueNAS adapter credentials and remote API handling.

## Current security boundaries

- The gateway binds to loopback by default. Exposing it on a LAN requires an
  explicit operator choice and a separate network/TLS review.
- With `CORENAS_API_TOKEN`, API requests can use a bearer token; otherwise
  loopback bootstrap creates a session. Sessions use HttpOnly, SameSite cookies.
- The first-boot token is hashed in local configuration. Credentials must never
  be committed or logged.
- OpenZFS detection and pool/dataset/import inspection are read-only and fail
  closed when tools or capabilities are unavailable.
- Installer planning is non-executable. No generic shell, partition, format,
  wipe, pool mutation, SMB/NFS mutation, or target-disk write is supported.
- The current audit and job surfaces are in-memory/read-only and are not a
  production audit or authorization system.
- CSRF protection, durable identity/roles, token rotation, TLS deployment,
  signed release policy, and full recovery controls remain unfinished.

Do not install the current image on a system containing irreplaceable data.
Use spare hardware or disposable VMs and report any boundary violation
privately.
