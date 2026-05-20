# CI/CD Pipeline Guide

## Overview

Automated CI/CD pipeline using GitHub Actions for continuous integration, testing, quality assurance, and deployment.

## Workflows

### 1. Tests Workflow (`.github/workflows/tests.yml`)

**Triggers:**
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`

**Jobs:**

#### Test Matrix
- Runs across Python 3.8, 3.9, 3.10, 3.11
- Linting with flake8
- Type checking with mypy
- Unit tests with pytest
- Code coverage report uploaded to Codecov

**Steps:**
```
1. Checkout code
2. Setup Python environment
3. Install dependencies with test requirements
4. Run linting checks
5. Run type checking
6. Run pytest with coverage
7. Upload coverage to Codecov
```

#### Integration Tests
- Runs on Ubuntu latest
- Starts OPC UA server service
- Runs integration test suite
- 10-minute timeout

### 2. Docker Workflow (`.github/workflows/docker.yml`)

**Triggers:**
- Push to `main` or `develop` branches
- Version tags (v*)
- Weekly schedule (Sunday)
- Manual workflow dispatch

**Jobs:**

#### Build and Push
- Builds Docker images for each component:
  - `opc-ua-server`
  - `opc-ua-clients`
  - `opc-ua-web`
- Pushes to GitHub Container Registry (ghcr.io)
- Uses BuildKit for efficient caching
- Only pushes on main branch, not on PRs

#### Test Docker Compose
- Builds all services
- Starts docker-compose
- Verifies services are healthy
- Cleans up services

### 3. Code Quality Workflow (`.github/workflows/quality.yml`)

**Triggers:**
- Push to `main` or `develop`
- Pull requests to `main` or `develop`

**Jobs:**

#### Code Quality Checks
- Format check with black
- Import sorting check with isort
- Linting with flake8 (JSON report)
- Type checking with mypy
- Security check with bandit
- All failures are non-blocking (continue on error)
- Reports uploaded as artifacts

#### Dependency Check
- pip-audit for outdated/vulnerable dependencies
- safety check for security vulnerabilities
- Non-blocking (for info only)

#### Documentation
- Markdown linting
- Verify key documentation files exist

### 4. Release Workflow (`.github/workflows/release.yml`)

**Triggers:**
- Version tags (v*)
- Manual workflow dispatch

**Jobs:**

#### Create Release
- Generates changelog from git log
- Creates GitHub release with changelog
- Builds and pushes Docker images
- Version is extracted from git tag

#### Publish Docs
- Builds Sphinx documentation (if configured)
- Deploys to GitHub Pages
- Non-blocking on failure

## Status Badges

Add to README.md:

```markdown
![Tests](https://github.com/YOUR_ORG/opc-ua-simulation/actions/workflows/tests.yml/badge.svg)
![Docker](https://github.com/YOUR_ORG/opc-ua-simulation/actions/workflows/docker.yml/badge.svg)
![Quality](https://github.com/YOUR_ORG/opc-ua-simulation/actions/workflows/quality.yml/badge.svg)
```

## Workflow Configuration

### Python Versions
Modify in `.github/workflows/tests.yml`:
```yaml
matrix:
  python-version: ['3.8', '3.9', '3.10', '3.11']
```

### Docker Registry
Change in `.github/workflows/docker.yml`:
```yaml
env:
  REGISTRY: ghcr.io  # or docker.io, quay.io, etc.
```

### Branch Protection

Protect main branch:
1. Settings → Branches
2. Add rule for `main` branch
3. Require status checks to pass:
   - tests (Python 3.11)
   - code-quality
   - build-and-push

### Secrets and Tokens

GitHub automatically provides:
- `GITHUB_TOKEN`: For pushing to container registry, creating releases
- `GITHUB_ACTOR`: Username for operations

Add custom secrets:
1. Settings → Secrets and variables → Actions
2. Add secret with key name
3. Use as `${{ secrets.SECRET_NAME }}`

Example secrets:
```yaml
DOCKER_REGISTRY_USER: dockeruser
DOCKER_REGISTRY_TOKEN: docker-token
PYPI_PUBLISH_TOKEN: pypi-token
```

## Performance Optimization

### Caching

Python dependencies cached automatically:
```yaml
cache: 'pip'
```

Docker layer caching:
```yaml
cache-from: type=registry,ref=${{ env.REGISTRY }}/image:buildcache
cache-to: type=registry,ref=${{ env.REGISTRY }}/image:buildcache
```

### Parallel Jobs

Jobs run in parallel by default:
```yaml
strategy:
  matrix:
    python-version: ['3.8', '3.9', '3.10', '3.11']
```

### Conditional Steps

Skip steps on PRs:
```yaml
if: github.event_name != 'pull_request'
```

Only on tags:
```yaml
if: startsWith(github.ref, 'refs/tags/')
```

## Monitoring Runs

### View Workflow Runs
1. Go to Actions tab
2. Select workflow
3. View run details

### View Logs
1. Click run
2. Expand job
3. View step output

### Download Artifacts
1. Click run
2. Scroll to "Artifacts"
3. Download reports

### Set Notifications
- GitHub: Settings → Notifications
- Email on workflow failures
- Slack integration: Add Slack GitHub action

## Troubleshooting

### Workflow won't trigger

**Check:**
- Branch name matches configuration
- Tag format is correct (v*)
- File paths in trigger are correct
- Secrets are defined

### Tests fail in CI but pass locally

**Debug:**
1. Check Python version matches
2. View full logs in Actions
3. Test with exact Python version: `python3.11 -m pytest`
4. Check environment variables

### Docker build fails

**Debug:**
1. View Docker build logs
2. Test locally: `docker-compose build`
3. Check Dockerfile syntax
4. Verify base image availability

### Container registry login fails

**Fix:**
1. Verify GITHUB_TOKEN has write permission
2. Check registry configuration
3. For Docker Hub, use custom secret with token

## Best Practices

### Workflow Design
- ✓ Keep workflows focused and single-purpose
- ✓ Use matrix strategy for testing multiple versions
- ✓ Cache dependencies for faster runs
- ✓ Use conditional steps to run only when needed
- ✓ Set timeouts to prevent hung jobs

### Security
- ✓ Use `GITHUB_TOKEN` with least privilege
- ✓ Never commit secrets in code
- ✓ Store sensitive data in Secrets
- ✓ Review actions from third parties
- ✓ Pin action versions to known commits

### Notifications
- ✓ Send failures to team Slack channel
- ✓ Create GitHub issues on failures
- ✓ Post results to PR comments
- ✓ Email on release deployment

### Documentation
- ✓ Document how to run tests locally
- ✓ Explain what each job does
- ✓ Keep README.md updated with badges
- ✓ Maintain troubleshooting guide

## Examples

### Only run on PR
```yaml
on:
  pull_request:
    branches: [main]
```

### Only run on tags
```yaml
on:
  push:
    tags: ['v*']
```

### Run on schedule
```yaml
on:
  schedule:
    - cron: '0 2 * * *'  # 2 AM UTC daily
```

### Matrix strategy
```yaml
strategy:
  matrix:
    os: [ubuntu-latest, windows-latest, macos-latest]
    python-version: ['3.8', '3.9', '3.10', '3.11']
```

### Conditional job
```yaml
jobs:
  deploy:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
```

## Reports and Artifacts

Generated during workflows:
- **Code Coverage**: `coverage.xml`, `htmlcov/`
- **Quality Reports**: `flake8-report.json`, `bandit-report.json`
- **Security Reports**: `safety-report.json`
- **Build Logs**: GitHub Actions logs
- **Docker Images**: Published to ghcr.io

Access artifacts:
1. Actions → Workflow run
2. Scroll to "Artifacts"
3. Download report

## Next Steps

1. **Setup Branch Protection**: Require status checks on main
2. **Add Slack Integration**: Notify team of failures
3. **Configure Code Coverage**: Set minimum coverage %
4. **Setup Auto-Deploy**: Auto-deploy from main branch
5. **Monitor Performance**: Check workflow run times

## References

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Workflow Syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)
- [Runner Environment](https://docs.github.com/en/actions/using-github-hosted-runners/about-github-hosted-runners)
- [Action Marketplace](https://github.com/marketplace)
