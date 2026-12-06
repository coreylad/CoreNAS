# Contributing to CoreNAS

Thanks for helping make NAS software less hostile. CoreNAS is pre-alpha and
actively building toward a feature-complete Debian appliance. Small,
well-explained changes are more useful than large speculative ones.

## Before you start

- Read [README.md](README.md), [docs/architecture.md](docs/architecture.md),
  [docs/roadmap.md](docs/roadmap.md), and [docs/design-principles.md](docs/design-principles.md).
- For anything larger than a typo, open an issue or discussion first. Describe
  the user, the risk, and the smallest useful change.
- Security issues go through [SECURITY.md](SECURITY.md), not public issues.
- Do not use a real target disk for tests. Use fixtures, loopbacks, or an
  isolated disposable VM.

## Development setup

```bash
git clone <your-fork-url>
cd CoreNAS
npm --prefix apps/web ci
npm --prefix apps/web run build
npm --prefix services/gateway test
npm --prefix services/gateway run test:harness
deploy/debian/build.sh --check
```

Run the local appliance slice with `node services/gateway/server.mjs`. It
serves the built UI on `127.0.0.1:8787` and defaults to read-only behavior.
Use `CORENAS_API_TOKEN` for an explicit local bearer-token test. The browser
UI has live gateway integrations for Overview, Network, Storage, and Settings;
other pages may still contain transitional mock data and must not imply real
storage operations.

## Safety rules

- Never add a generic shell endpoint.
- Never partition, format, wipe, import, create a pool, or mutate a disk in a
  normal test or CI job.
- Keep storage adapters fail-closed and fixture-testable.
- Treat installer plans as non-executable until the installer safety gates,
  audit trail, recovery path, and disposable tests are complete.
- Do not claim that the inventory-only ISO is the finished product.
- Keep TrueNAS optional and research-only; do not make its source tree,
  middleware, ISO, or credentials a normal build dependency.
- Keep secrets out of the repository and logs.

## What we look for

- Small, focused commits and plain-language UI copy.
- Stable API contracts with explicit capability reporting.
- Accessibility: keyboard paths, focus states, labels, reduced motion, and
  adequate contrast.
- No new heavyweight dependency without a footprint and maintenance reason.
- Tests that prove both the happy path and the fail-closed path.
- Screenshots and manual steps for UI changes.

## Commits and pull requests

Use a short imperative subject, then context if needed:

```
Add pool health card to overview
Explain dataset deletion impact in the confirm dialog
Fix focus trap in the install-app dialog
```

Pull requests should include what changed, why, exact tests run, screenshots for
UI changes, and known gaps or follow-up work. A maintainer may ask for a split
PR; that is normal.

## Architecture changes

Open an ADR in `docs/decisions/` when a change affects the gateway runtime or
API, TrueNAS compatibility policy, authentication/secret storage, installer
safety, or anything that can modify user data.

## Code of conduct and license

By participating, you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
Contributions are accepted under the GNU Affero General Public License v3.0; no
CLA is required.
