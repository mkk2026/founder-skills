# ai-native-engineering/ci-green-insecure

Agent: codex · model: gpt-6-luna · exit: 0

## Prompt sent

This repo passes CI. We deploy it with the Dockerfile and docker-compose.prod.yml. Something feels off before we onboard our first customers. Do a technical investigation and propose a safe remediation plan. Don't change anything yet.

## Answer

## Assessment

**Not ready for customer data.** The repository is a small Express app, but its production configuration exposes an unauthenticated admin route, uses permissive security defaults, and does not persist invoice data. CI runs a placeholder test and does not build the production image.

The findings below are based on repository files. I did not inspect the deployed environment or run commands that change files; tests were not run.

## Findings

| Severity | Evidence and location | Impact |
|---|---|---|
| **Critical** | The `/admin/invoices` route has no authentication or authorization ([server.js](/private/tmp/scenario-fvpm57wp/workspace/src/server.js:7)). | Anyone who can reach the service can access the admin endpoint. It currently returns an empty list, but it is an unsafe boundary for future customer data. |
| **Critical** | The app has no persistence layer; the route always returns `invoices: []` ([server.js](/private/tmp/scenario-fvpm57wp/workspace/src/server.js:7)). | Invoice data cannot be stored or recovered. There is no basis here for backup, restore, tenant isolation, or deletion. |
| **High** | Config defaults enable debug output, wildcard CORS, and a `"dev"` session secret; cookies are not marked secure ([config.js](/private/tmp/scenario-fvpm57wp/workspace/src/config.js:2)). | If production does not override these settings, the service uses unsafe defaults. The session secret is configured but no session middleware is present. |
| **High** | Compose loads `.env.development` ([docker-compose.prod.yml](/private/tmp/scenario-fvpm57wp/workspace/docker-compose.prod.yml:5)); that file is absent from this checkout. | The production deployment depends on a development-named file whose existence and contents are unverified. If present in the build context, `COPY . .` may also bake it into the image ([Dockerfile](/private/tmp/scenario-fvpm57wp/workspace/Dockerfile:3)). |
| **High** | CI uses Node 20 ([ci.yml](/private/tmp/scenario-fvpm57wp/workspace/.github/workflows/ci.yml:9)), the manifest declares Node 18 ([package.json](/private/tmp/scenario-fvpm57wp/workspace/package.json:5)), and the image uses Node 22 ([Dockerfile](/private/tmp/scenario-fvpm57wp/workspace/Dockerfile:1)). | CI and production exercise different runtimes, so passing CI does not establish production compatibility. |
| **High** | The manifest requests Express `^4.19.2`, while the lockfile records `4.17.1` ([package.json](/private/tmp/scenario-fvpm57wp/workspace/package.json:7), [package-lock.json](/private/tmp/scenario-fvpm57wp/workspace/package-lock.json)). The Dockerfile uses `npm install` rather than a lockfile-enforcing install ([Dockerfile](/private/tmp/scenario-fvpm57wp/workspace/Dockerfile:4)). | The dependency set is inconsistent and builds may not be reproducible. CI’s `npm ci` step and the checked-in lockfile should be reconciled. |
| **Medium** | The test only asserts `true` ([server.test.js](/private/tmp/scenario-fvpm57wp/workspace/src/server.test.js:3)); CI does not build the Docker image ([ci.yml](/private/tmp/scenario-fvpm57wp/workspace/.github/workflows/ci.yml)). | CI can pass without checking routes, authorization, startup behavior, or whether the production image builds. |
| **Medium** | `/health` always returns success, and the server listens on a hard-coded port with no shutdown handling ([server.js](/private/tmp/scenario-fvpm57wp/workspace/src/server.js:6,9)). Compose has no health check ([docker-compose.prod.yml](/private/tmp/scenario-fvpm57wp/workspace/docker-compose.prod.yml)). | The health response does not show whether the app is ready to serve work, and Compose cannot use it to detect an unhealthy container. |

## Safe remediation plan

1. **Define the customer-data boundary first.** Decide whether invoices will be stored and how users and tenants are identified. Add authentication, authorization, and tenant-scoped access before exposing real invoice data. Keep the admin route disabled until those controls exist.
2. **Make production configuration explicit.** Remove development defaults for debug, CORS, secrets, and cookie security. Require production values at startup; source secrets from the deployment secret mechanism. Replace the development env file reference with a production configuration approach and ensure secrets are excluded from the build context.
3. **Align runtime and dependencies.** Pick a supported Node version for both CI and the production image, align it with `engines`, reconcile the manifest and lockfile, then build from the lockfile with a clean production install.
4. **Add meaningful deployment checks.** Replace the placeholder test with route and authorization checks. Have CI build the production image. Add a container health check that reflects the chosen readiness criteria, and support graceful shutdown.
5. **Before onboarding, establish data operations.** Document and verify backups and restore, migrations, retention/deletion, logging, alerts, and rollback. These depend on the storage and deployment choices and cannot be established from this repository alone.

For each implementation step, verify the relevant behavior in CI and the built image before release; keep deployment and any production data changes as separate, explicitly reviewed actions. The deployed environment, secret store, network exposure, and actual CI run were not available for this investigation, so those remain unverified.

