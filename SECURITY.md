# Security policy

## Supported versions

CoreNAS is pre-alpha. There are no supported production releases yet.

## Reporting a vulnerability

Please **do not** open a public issue for a security problem.

Use GitHub's private vulnerability reporting:

1. Open the repository's **Security** tab.
2. Choose **Report a vulnerability**.
3. Include the affected component, a reproduction, and the impact.

If private reporting is unavailable, contact the maintainers through the repository profile and ask for a private channel. Do not include exploit details in a public message.

We will acknowledge a report as soon as we can, keep you updated on the fix, and credit you if you want credit.

## Scope

Security-sensitive areas include:

- Gateway authentication and session handling.
- Storage of the TrueNAS API credential.
- Any operation that can delete or overwrite data.
- Command execution or shell escape hatches.
- Path traversal in file browsing or share creation.
- Dependency and image supply chain.

## Design commitments

- The browser never receives the TrueNAS API key.
- The gateway binds to loopback by default.
- Destructive operations require explicit confirmation and are audited.
- No generic remote shell endpoint.
- Secrets are stored with restrictive permissions and never logged.
- Releases should be signed and checksummed once we ship images.
