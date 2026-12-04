# Contributing to CoreNAS

Thanks for wanting to make NAS software less hostile. This project is early; small, well-explained changes are more useful than large speculative ones.

## Before you start

- Read [README.md](README.md), [docs/architecture.md](docs/architecture.md), and [docs/design-principles.md](docs/design-principles.md).
- For anything larger than a typo, open an issue or discussion first. Describe the problem, the user, and the smallest useful change.
- Security issues go through [SECURITY.md](SECURITY.md), not public issues.

## Development setup

```bash
git clone <your-fork-url>
cd CoreNAS/apps/web
npm install
npm run dev
```

Build check:

```bash
npm run build
```

There is no gateway implementation yet. The web app uses mock data from `apps/web/src/data/mock.ts`.

## What we look for

- **Small, focused commits.** One logical change per commit.
- **Plain language.** UI copy should be understandable without storage jargon; technical names belong in secondary text.
- **Accessibility.** Keyboard paths, focus states, labels for icon-only buttons, reduced motion.
- **No new heavyweight dependencies** without a short note in the PR explaining why the platform or browser cannot do it.
- **No direct database access** to TrueNAS middleware. Use the API.
- **No secrets in the repo.** API keys, tokens, and hostnames belong in local config.

## Commit messages

Use a short imperative subject, then context if needed:

```text
Add pool health card to overview
Explain dataset deletion impact in the confirm dialog
Fix focus trap in the install-app dialog
```

## Pull requests

Include:

1. What changed and why.
2. How you tested it (commands, browser, screen size).
3. Screenshots for UI changes.
4. Any follow-up work or known gaps.

A maintainer may ask you to split a PR. That is normal.

## Design and architecture changes

Open a short ADR (architecture decision record) in `docs/decisions/` when a change affects:

- The gateway runtime or API contract.
- The upstream TrueNAS compatibility policy.
- Authentication or secret storage.
- Anything that can delete or modify user data.

## Code of conduct

By participating, you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

Contributions are accepted under the GNU Affero General Public License v3.0. No CLA is required.
