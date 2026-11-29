# FAKE JOB TRAP Public Information Demo: Deployment Guide

## Purpose and boundary

This guide publishes a **static information website** on Render's free Static Site offering. Render currently describes static sites as free to deploy, while noting that bandwidth and build minutes count against workspace included usage ([free deployment docs](https://render.com/docs/free), [static site docs](https://render.com/docs/static-sites)). This is a zero-cost configuration only while usage remains within the included amounts and no paid add-ons/services are selected. It explains the academic prototype, methodology, model design, test results, architecture, and limitations. It does not provide job-ad input, live prediction, or a connection to FastAPI.

The existing local frontend and prediction workflow are left in place. The public build has a separate HTML entry point, React component, Vite configuration, output directory, and Render blueprint. The public site does not import the API client or model artifacts. Its prominent notice says public prediction is unavailable.

The trained model and dataset rights remain unresolved. This static project overview does not publish or execute either artifact and does not cure those rights questions. Before publishing, decide repository visibility explicitly and verify that ignored data, model files, credentials, virtual environments, and generated artifacts are not staged. This project already has Git history; do not initialize another repository. Do not add these files to the public site assets.

## Files used

- `frontend/public-demo.html` — separate static build entry.
- `frontend/src/PublicDemo.tsx` and `frontend/src/public-demo.css` — informational page using the existing dark navy, teal, and blue visual identity.
- `frontend/vite.public.config.ts` — isolated Vite build to `frontend/dist-public/`; no backend proxy or API endpoint is configured.
- `render-public-demo.yaml` — one free Static Site service only; it does not define the backend.
- `.gitignore` excludes `frontend/dist-public/` and existing private model/data artifacts.

The page contains only project facts supported by the current project record: processed split sizes, model design, held-out metrics, and explicit caveats about the small balanced same-source dataset, external validation, uncalibrated scores, EMSCAD lineage, and unresolved rights.

## Local production build

From the project root in PowerShell:

```powershell
Set-Location '<project-root>\frontend'
pnpm run build:public
```

The static files are written to `frontend/dist-public/`. The normal local application continues to use `pnpm run dev` and `pnpm run build`; those commands retain the existing prediction UI. The public build has no form, API client, backend URL, or simulated output.

For a local preview of the public output:

```powershell
pnpm exec vite preview --config vite.public.config.ts --host 127.0.0.1
```

Open the local address printed by Vite. Stop it with `Ctrl+C` after review.

## GitHub setup (manual; no repository is created by this guide)

1. This workspace is already a Git repository. Review `.gitignore`, branch, remote, and pending files. Do not run `git init` or force-add ignored paths.
2. Create or select a GitHub repository in your own account and verify its visibility and access. This guide does not create it.
3. In PowerShell, from the project root, stage only the reviewed website source and guide (do not initialize Git or use `git add -A`):

   ```powershell
   Set-Location '<project-root>'
   git add .gitignore render-public-demo.yaml docs/public-demo-deployment-guide.md frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml frontend/public-demo.html frontend/tsconfig.public.json frontend/vite.public.config.ts frontend/src/PublicDemo.tsx frontend/src/public-demo.css
   git status --short
   git diff --cached --name-only
   ```

   Review every staged path. `frontend/node_modules/`, `frontend/dist/`, `frontend/dist-public/`, virtual environments, raw/processed data, and model artifacts must not appear. If any sensitive path appears, unstage it and correct the ignore/staging selection before continuing.
4. Commit and connect to the approved repository using the URL shown by GitHub:

   ```powershell
   git commit -m "Prepare public FAKE JOB TRAP information demo"
   git remote add origin <GitHub-repository-URL>
   git push -u origin main
   ```

   This guide does not execute these commands or push anything.
5. Keep repository contents limited to approved files. Render needs access to the repository to build it; the deployed static site itself will be publicly viewable.

Public source publication requires a separate review of every included file and the unresolved dataset/model rights. Do not publish model/data artifacts. If the chosen repository visibility or Render access is unsuitable, stop and resolve access without changing visibility as a workaround.

## Render setup

The supplied `render-public-demo.yaml` defines only a static site. It has no API service, plan charge, secret, or model artifact source. Render Static Sites are the free service type; no paid plan should be selected.

1. Sign in to Render and connect the approved GitHub repository.
2. Choose **New → Blueprint** and select the repository, or create a Static Site with the equivalent settings below.
3. For Blueprint deployment, select `render-public-demo.yaml` as the Blueprint file. Confirm the preview contains exactly one service named `fake-job-trap-public-demo`, of type Static Site, with no backend service.
4. If configuring a Static Site manually, use:

   | Setting | Value |
   |---|---|
   | Name | `fake-job-trap-public-demo` |
   | Branch | Your reviewed deployment branch |
   | Root Directory | `frontend` |
   | Build Command | `corepack enable && corepack prepare pnpm@11.25.0 --activate && pnpm install --frozen-lockfile && pnpm build:public` |
   | Publish Directory | `dist-public` |
   | Environment | `NODE_VERSION=22.12.0` |

5. Confirm that the service is a free Static Site. Do not create or link `fake-job-trap-api`, configure `VITE_API_BASE_URL`, upload a model, or set model download credentials. Do not upgrade services or add paid products; check usage in the dashboard and disable deployment if you approach included workspace limits.
6. Review the build log and open the generated `onrender.com` URL.
7. Check the page on desktop and mobile widths. Confirm the banner **“Live public prediction is unavailable”** is visible, no upload or prediction form exists, and the page makes no requests to the API. The site is informational only.

## Content and legal checks before making the URL public

- Preserve the disclosure that the chosen GPLSI data is EMSCAD-related and the underlying advertisement/model rights are unresolved.
- Keep test scores labelled as held-out results on a small, balanced, same-source dataset. Do not describe them as production-market performance.
- Keep the limitations around no external validation, no calibration, and no guarantee of fraud detection.
- Do not add raw examples, dataset rows, credentials, checkpoints, vocabulary, or other artifacts to the site.
- Do not imply that Render hosting or a public information page grants dataset or model rights.

## Rollback

Use the Render dashboard to suspend/delete only the static demo service if the content or build needs to be withdrawn. The local prediction application is a separate service/workflow and is not affected. Revert the deployment branch to a reviewed commit or disable automatic deploys before making corrections. Do not remove or replace the existing local model files as part of rollback.
