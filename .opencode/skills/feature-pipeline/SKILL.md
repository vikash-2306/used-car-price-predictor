---
name: feature-pipeline
description: Use when adding a new feature end-to-end to the used car price predictor (backend endpoint + frontend UI + tests). Covers the full increment workflow.
---

# Feature Pipeline Skill

## When to Use
You are adding a new user-facing capability (e.g., "batch prediction", "price history chart", "model comparison").

## Workflow

### Step 1: Define the increment
Write a one-paragraph scope in the conversation. Include:
- New API endpoint(s) and request/response shape
- New frontend component(s)
- Which existing files change

### Step 2: Backend (delegate to @backend-dev)
Prompt: "Implement <endpoint> with Pydantic schema <name>. Add tests for valid and invalid input. Run pytest and ruff."

### Step 3: Frontend (delegate to @frontend-dev)
Prompt: "Add <component> that calls <endpoint>. Fetch any options from /metadata. Run npm run build."

### Step 4: Acceptance (delegate to @reviewer)
Prompt: "Review the changes against AGENTS.md Definition of Done."

### Step 5: If REJECTED
Send the reviewer's reason back to the relevant dev agent. Do not merge until ACCEPTED.

## Anti-Patterns
- Do not skip Step 4.
- Do not add features not in the increment scope.
- Do not hardcode data in frontend to "make it work".
