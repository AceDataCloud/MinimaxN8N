# MiniMax H3 — n8n community node

MiniMax H3 generation and task queries for n8n, using [AceDataCloud's API](https://platform.acedata.cloud/documents/minimax-videos?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=minimaxn8n_readme_documents_minimax_videos). Maintained by **Ace Data Cloud**; this is an AceDataCloud integration and does not claim to be an official node from the model developer.

Package: `@acedatacloud/n8n-nodes-minimax` · License: MIT.

## Installation

On self-hosted n8n, open **Settings → Community Nodes → Install** and enter `@acedatacloud/n8n-nodes-minimax`. See the [n8n community-node installation guide](https://docs.n8n.io/integrations/community-nodes/installation-and-management/).

n8n Cloud requires verified community nodes. npm publication does not establish verification; check the current node panel for availability.

## Credentials

1. Open [Ace Data Cloud → Applications](https://platform.acedata.cloud/console/applications?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=minimaxn8n_readme_api_key). Sign in, or register an account first.
2. Find **General application**. A general key can use the services available to your account; a dedicated application's key is limited to its service. Check the required service/model access and [current pricing](https://platform.acedata.cloud/models?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=minimaxn8n_readme_pricing).
3. If no key is shown on the **General application** card, select **Create API Key** first. Copy the **API Key** from the application card, or open **Keys / Manage Keys → Create** to create a separate key for this integration. Give it a recognizable name so you can revoke or rotate it independently.
4. When creating a separate key in **Keys / Manage Keys → Create**, review **Expiration Time**, **Set Usage Limitation**, and **Allowed APIs**. Enable only the restrictions you need, allow the operations you will call, then click **Create** and copy the token from the key list. Task lookup does not grant permission to submit a generation. Confirm the application's balance can cover your first request; any trial allowance is whatever your account currently displays.
5. Copy only the token value, without quotation marks, spaces, or `Bearer `. An API Key / API Token field expects this raw value; only a manually configured HTTP `Authorization` header needs the `Bearer ` prefix. A `platform-...` account-management token cannot replace a generation API key.

![Copy an application API key or open Manage Keys](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/get-api-key-en.png)

![Create a separately named key with optional restrictions](https://raw.githubusercontent.com/AceDataCloud/NanoBananaDify/2522b2f57210597af2db866445319334a1677a23/_assets/tutorial/create-api-key-en.png)

Save the key in the client's credential store or the environment variable shown below. Never put it in a prompt, shared workflow, screenshot, or Git commit. If authentication fails, check the full copied value, application/service access, expiration, usage limit, and balance before creating another key.

In n8n, open a node and create a **MiniMax H3 API** credential. Paste the raw value into **API Token**, save, and select this credential on every node that needs it, including task readers.

The token is masked, stored in n8n's credential store and sent as a Bearer token only to `https://api.acedata.cloud`. A direct model-provider subscription is not an AceDataCloud API token.


## Operations

| Resource | Operation          | Purpose                              |
| -------- | ------------------ | ------------------------------------ |
| Video    | Generate           | Text-to-video                        |
| Video    | Animate Frames     | First frame and optional last frame  |
| Video    | Reference to Video | Image, video and audio references    |
| Task     | Get / Get Many     | Query one or up to 50 known task IDs |

This node exposes the published `MiniMax-H3` model at 768P or 2K for 4–15 seconds. It does not expose H3 Max, prompt enhancement or regeneration. The default is 768P, four seconds and a 16:9 ratio.

On node version 1.1, open **Options** to change the model, resolution, duration, or aspect ratio where offered. **Animate Frames** keeps **First Frame URL** on the main form and offers **Last Frame URL** in Options. **Reference to Video** keeps all three reference inputs on the main form. Version 1 workflows keep their original parameter layout.

- Text prompts are required and limited to 7000 characters. Text-only generation requires a fixed aspect ratio.
- Frame animation requires a first frame, allows an optional last frame, and uses the adaptive ratio. Frame inputs are separate from reference inputs.
- Reference mode accepts up to nine images, three videos and three audio files, with at most 12 reference files total. Media availability and format constraints are validated by the service.
- Public HTTP(S) URLs, existing `mm_file://` references, and matching image/video/audio Base64 data URIs are supported. The node does not upload local files.
- The native task API returns `{ "task": {...} }` for a single query. Simplified results expose completed video content as `data.url`, preserve `usage`, and terminate polling for failure or cancellation. A task reported as succeeded without a video URL is treated as failed. Results must match the requested task IDs. Raw output returns the native task object for a matching ID.

Additional examples: [frame animation](examples/animate-frames.json), [reference generation](examples/reference-video.json).

## Workflow examples

Import [generate and wait](examples/generate-and-wait.json), select your credential on both service nodes and edit the prompt. Creation submits once with `async: true`, returning `taskId`, `status: "submitted"`, `finished: false` and `successful: null`. It then polls every 15 seconds with a separate 30-minute deadline. A submission acknowledgment is not a finished generation. Completion returns `finished: true`; check `successful` before consuming media.

The polling loop never returns to Create. A deadline does not cancel a submitted task: save its ID and query it later. Disable **Simplify** to inspect native task data.

Import the [AI Agent task tool](examples/ai-agent-task-tool.json) to query an existing task through an Agent. Set the existing task ID, service credential and your chosen chat-model credential before running. This example incurs any chat-model usage but does not generate new media.

## Billing, retries and data

Generation uses your AceDataCloud balance. Check the [service documentation](https://platform.acedata.cloud/documents/minimax-videos?utm_source=opensource&utm_medium=referral&utm_campaign=evergreen&utm_content=minimaxn8n_readme_documents_minimax_videos) for current models, limits and pricing. The node preserves your model selection and never substitutes a model.

Creation requests are not automatically retried. Re-running a creation node or enabling retry-on-fail can create another paid task. After a timeout, retain the existing task ID and query its state where possible. Each incoming n8n item produces its own request, so multiple input items can incur multiple charges. Task queries do not generate another paid task.

Only configured prompts, media references and request parameters are sent to AceDataCloud. Public media URLs must be accessible to the service. The node has no telemetry, filesystem access, environment-variable access or additional runtime dependencies. Optional callbacks must be public HTTPS URLs.

## Development

```sh
pnpm install --frozen-lockfile
pnpm run build
pnpm run lint
pnpm test
```

Node.js 24 and the official `@n8n/node-cli` are used in CI. Tests exercise payload validation, async completion, media constraints, error handling and input-item pairing without paid network calls. CI builds twice and loads the package in n8n 2.42.3, reaching credential validation without generating media. Programmatic nodes keep model-specific input validation and task-response normalization explicit while using n8n's authenticated HTTP helper.

Release merged code with the [Publish workflow](.github/workflows/publish.yml), which runs validation and publishes with npm provenance. Keep published versions immutable. Icons are bundled from the Studio service catalog; see [asset provenance](assets/README.md).

## Support

Report issues at [AceDataCloud/MinimaxN8N](https://github.com/AceDataCloud/MinimaxN8N/issues) with the package version, n8n version, operation and a redacted error. Never include API tokens or private generation content.
