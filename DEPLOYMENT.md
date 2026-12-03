# Deployment

## Azure services I would use:

- Azure Container Apps: run the backend API (the Docker image). Simple, no need to manage a server or Kubernetes, and it keeps old revisions.
- Azure Container Registry (ACR): store the Docker images, tagged with the git commit.
- Azure Static Web Apps: host the React frontend.
- Azure Key Vault: store the secrets (`JWT_SECRET`, `LLM_API_KEY`).
- Azure Files: a volume mounted at `/data` so the SQLite file is not lost when the container restarts.
- Log Analytics and Application Insights: logs, metrics and alerts.

## Secrets and identities:

- GitHub talks to Azure with OIDC (federated credential), so there is no Azure password stored in GitHub. The old workflow used the ACR admin password, I removed it.
- The Container App has a managed identity. It pulls the image from ACR (AcrPull) and reads the secrets from Key Vault. Secrets are never written in the workflow or in the code.
- The only secret left in GitHub is the Static Web Apps deploy token, stored per GitHub environment.
- The old `JWT_SECRET` was committed in the repo, so it must be treated as leaked. Create a new one in Key Vault before going live.

## Environments and how a change moves:

- dev: the developer laptop (`docker-compose`).
- staging: same setup as production, own resource group, own secrets and own data.
- production: needs a manual approval in GitHub.

1. Open a pull request: backend tests and frontend build must pass.
2. Merge to `main`: tests run again, then the image is built once and tagged with the commit.
3. Deploy to staging, then smoke test `/health`.
4. Someone approves, then the same image is deployed to production and smoke tested again.

## Rollback:

- Every image is tagged with the commit, so the old image is still in ACR. Redeploy the previous tag with `az containerapp update --image <acr>/relay-api:<previous commit>`. It takes about 1-2 minutes.
- The web app is rolled back by re-running the deploy of the previous commit.
- The database only gets new tables (`CREATE TABLE IF NOT EXISTS`), so an old version still works with the new database. I would also take a snapshot of the Azure Files share before each production release.

## What I would monitor:

- API: `/health`, error rate (5xx), response time, container restarts, CPU and memory.
- Security: many failed logins, many 401/404 from one user.
- Assistant: the `assistant_audit` table, which has the agent, the tools called, `duration_ms` and the status. Alert if timeouts or errors go up, or if the model gets slow. Also watch the LLM cost per day.
- Alerts go to the support engineer by email or Teams.