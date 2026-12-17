# Contributing to Frostmas Studios

Thank you for contributing to **Frostmas Studios** projects.

## Code of Conduct

All participants are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

## Reporting Bugs & Suggesting Features

- Search existing issues before opening a new one.
- Use the **Bug Report** template and always include:
  - Minecraft version
  - Mod loader (`Fabric`, `Forge`, or `NeoForge`) and version
  - Mod version
  - Relevant `logs/latest.log` or crash report
  - Clear reproduction steps

## Pull Request Guidelines

1. **Branching:** Base feature or bugfix branches off the repository's active development branch (`dev/*`), never directly off `main`.
2. **Multi-Version Parity:** Place shared logic, registries, and assets in `shared/` where applicable, and keep loader/version adapters isolated to their target modules.
3. **Verification:** Confirm affected Minecraft versions and loaders compile and pass tests cleanly before opening a PR.
4. **Clean Commits:** Write clear, imperative commit messages and keep unrelated formatting or local environment files out of commits.
