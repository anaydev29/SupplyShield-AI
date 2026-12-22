# `v0.1.0` Public Open-Source Release Checklist

Complete these final GitHub repository UI items after pushing the `v0.1.0` tag:

- [x] Public repository created at `https://github.com/rajshekharbind/SupplyShield-AI`
- [x] `LICENSE` (`Apache-2.0`), `NOTICE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `AUTHORS.md` published
- [x] Issue templates (`bug_report`, `feature_request`, `task_request`) and PR template published
- [x] `docs/COMMIT_CONVENTIONS.md`, `docs/ARCHITECTURE.md`, `docs/LICENSES.md`, `docs/ML_MODEL_CARD.md`, `docs/API_REFERENCE.md` published
- [x] GitHub Actions CI running `ruff`, `pytest`, `gitleaks`, `tsc --noEmit`, and `next build`
- [x] All 82 Python tests passing + Next.js production build clean
- [x] `CHANGELOG.md` and Git tag `v0.1.0` pushed
- [ ] **GitHub UI:** Enable **Branch protection** on `main` (require PR, 1 approval, passing CI checks, block force push)
- [ ] **GitHub UI:** Enable **Discussions** and **Projects**
- [ ] **GitHub UI:** Create labels (`good first issue`, `help wanted`, `bug`, `enhancement`, `backend`, `frontend`, `agentic-ai`, `machine-learning`, `database`, `testing`, `security`, `documentation`, `needs-triage`, `in-progress`, `blocked`)
- [ ] **GitHub UI:** Create initial starter issues from `docs/STARTER_ISSUES.md`
- [ ] **GitHub UI:** Draft GitHub Release from tag `v0.1.0` pasting notes from `CHANGELOG.md`
