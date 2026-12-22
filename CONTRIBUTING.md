# Contributing to SupplyShield AI

Thank you for your interest in contributing to **SupplyShield AI**! We welcome developers, students, researchers, designers, and open-source enthusiasts.

## 1. Before You Start
- Read [README.md](README.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and [docs/LICENSES.md](docs/LICENSES.md).
- Search existing issues and pull requests to avoid duplicate work.
- Ask clarifying questions on the issue thread if requirements are unclear.

## 2. Issue Assignment Policy (Required)
**Please do not start implementing an issue until a maintainer has assigned it to you.**

1. Find an open issue (look for `good first issue` or `help wanted` labels).
2. Comment that you would like to work on it and briefly note your plan.
3. Wait for maintainer confirmation and assignment.
4. Begin development only after assignment.
5. If you can no longer continue, leave a quick comment so the issue can be reassigned.

## 3. Development Workflow
1. Fork the repository on GitHub.
2. Clone your fork and add the `upstream` remote:
   ```bash
   git clone https://github.com/YOUR_USERNAME/SupplyShield-AI.git
   cd SupplyShield-AI
   git remote add upstream https://github.com/ORIGINAL_OWNER/SupplyShield-AI.git
   git checkout -b fix/short-issue-description
   ```
3. Copy `.env.example` to `.env` for local configuration (never commit `.env`).
4. Implement your focused change with clear docstrings and tests.
5. Run relevant checks locally (`ruff`, `pytest`, frontend lint/build as applicable).
6. Commit using [Conventional Commits](docs/COMMIT_CONVENTIONS.md) (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `ci:`, `security:`) — keep each commit atomic and meaningful (no empty/padded commits).
7. Push to your fork and open a pull request against `main`.

## 4. Pull Request Rules
- Every PR must reference an assigned issue (`Closes #ISSUE_NUMBER`).
- Keep PRs focused on a single issue — no unrelated refactors or formatting churn.
- Add or update tests and documentation when behavior changes.
- **Zero-cost & license rule:** Do not add paid-only dependencies or bundle copyleft/AGPL/non-OSI libraries into the Apache-2.0 core without maintainer approval.
- **Safety & honesty rule:** Never fabricate real capacities, buyer commitments, prices, or claim ML predictions establish food safety. Label synthetic data clearly.
- **No secrets:** Never commit API keys, tokens, credentials, or private partner data.
- Ensure all required GitHub Actions CI checks pass.

## 5. Review & Merge Policy
- All PRs require at least one maintainer review before merging into `main`.
- Maintainers may request changes; please address comments promptly and push updates to the same branch.
- Opening a PR does not guarantee acceptance or merging.

## 6. Communication
Be respectful, constructive, and patient. All participants agree to follow our [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
