# Deployment Guide - Google Cloud Run

This guide details the process for deploying the `match-the-reel-mcp` service to Google Cloud Run.

## Prerequisites

1.  A Google Cloud Platform (GCP) project.
2.  `gcloud` CLI installed and authorised.
3.  Docker installed locally (for manual builds).
4.  A Firebase project with Firestore enabled.

## Environment Variables

The following environment variables must be configured in Cloud Run:

| Variable | Description |
| :--- | :--- |
| `FIREBASE_PROJECT_ID` | Your Firebase Project ID. |
| `FIREBASE_CLIENT_EMAIL` | The client email from your Service Account. |
| `FIREBASE_PRIVATE_KEY` | The private key from your Service Account (ensure newlines are handled). |
| `OAUTH_CLIENT_ID` | The OAuth 2.1 Client ID for the MCP server. |
| `OAUTH_CLIENT_SECRET` | The OAuth 2.1 Client Secret. |
| `BASE_URL` | The public URL where the service will be hosted. |

## Deployment Steps

### 1. Initialise GCP Project

Ensure the necessary services are enabled:

```bash
gcloud services enable run.googleapis.com artifactregistry.googleapis.com
```

### 2. Create Artifact Registry

Create a repository to store the Docker images:

```bash
gcloud artifacts repositories create match-the-reel-mcp \
    --repository-format=docker \
    --location=europe-west2 \
    --description="Docker repository for match-the-reel-mcp"
```

### 3. Build and Push Image

Build the image locally using the provided `Dockerfile` and push it to the registry:

```bash
# Define variables
PROJECT_ID=$(gcloud config get-value project)
IMAGE_URL="europe-west2-docker.pkg.dev/${PROJECT_ID}/match-the-reel-mcp/service:latest"

# Build image
docker build -t ${IMAGE_URL} .

# Push image
docker push ${IMAGE_URL}
```

### 4. Deploy to Cloud Run

Deploy the service, ensuring all environment variables are set:

```bash
gcloud run deploy match-the-reel-mcp \
    --image ${IMAGE_URL} \
    --platform managed \
    --region europe-west2 \
    --allow-unauthenticated \
    --set-env-vars "FIREBASE_PROJECT_ID=your-project-id" \
    --set-env-vars "FIREBASE_CLIENT_EMAIL=your-service-account-email" \
    --set-env-vars "FIREBASE_PRIVATE_KEY=your-private-key" \
    --set-env-vars "BASE_URL=https://your-service-url.a.run.app"
```

## CI/CD Optimisation

The provided GitHub Actions workflow (`.github/workflows/ci.yml`) is configured to run linting and tests on every push. For automated deployment, you can extend this workflow to build and deploy to Cloud Run using the `google-github-actions/auth` and `google-github-actions/deploy-cloudrun` actions.
