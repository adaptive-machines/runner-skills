---
name: runner-connect-store
description: >-
  Connects Runner to your AI app over MCP and checks that the connection works.
  Adds Runner as a custom connector with the server URL https://api.runnerai.com/mcp;
  you sign in in the browser, with no API key. In Claude Code it runs
  `claude mcp add --transport http runner https://api.runnerai.com/mcp`. If the workspace
  has no store yet, the AI app creates one with Runner’s create_project tool right after
  sign-in. Use when someone says connect Runner, set up the Runner MCP, add Runner to
  Claude or ChatGPT, or a Runner skill cannot reach the store. Not for building or
  changing the store itself; once connected, use the skill made for that job.
license: MIT
metadata:
  author: Runner
  version: "0.1.0"
  pillar: start
  requires: none
  access: none
---

# Connect Runner Store

Connects your AI app to your Runner workspace over MCP and verifies that your store is reachable.

## Inputs

- Which AI app you are using (Claude, ChatGPT, Claude Code, Codex, Cursor, or another MCP client).
- Whether you want **Read** access (audits and research) or **Read and make changes** access (building pages and updating products).

## Steps

1. Check whether the `list_stores` tool is already available in this session.
   - If it is available, call `list_stores` to confirm the connection works and show the connected store(s).
   - If the workspace has no store yet and `create_project` is available, offer to create one with `create_project`, then call `list_stores` to verify.
2. If `list_stores` is not available, guide the user to connect based on their AI app:
   - **Claude / ChatGPT (Custom Connector):** Add a custom MCP connector named `Runner` with Server URL `https://api.runnerai.com/mcp`. Sign in through the browser OAuth flow (no API key needed) and choose the workspace and permission level (**Read** or **Read and make changes**).
   - **Claude Code:** Run:
     ```bash
     claude mcp add --transport http runner https://api.runnerai.com/mcp
     ```
     Then complete browser sign-in when prompted.
   - **Full setup guide:** https://www.runnerai.com/docs/en/guides/apps-and-integrations/claude-chatgpt?utm_source=skills&utm_medium=skill&utm_campaign=runner-connect-store
3. Once the user completes sign-in, call `list_stores` again to confirm the connection is active.

## Output format

- **Connection status:** Connected (with store name and ID) or step-by-step setup instructions.
- **Next step:** Suggest the specific Runner skill for what the user wants to do next.

## Rules

- Never ask for passwords, session cookies, or API keys in chat.
- To disconnect later, direct the user to **Settings → Workspace general → Connected apps** in Runner.
- Do not make store edits in this skill; once connected, hand off to the task-specific skill.
