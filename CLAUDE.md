# XTREE project instructions

You are working in the XTREE repository. The source project is https://github.com/hoffmannerik1-eng/Ai-pro.

## First task: safe migration
1. Inspect this repository and the complete Ai-pro source repository before changing anything.
2. Preserve all original Ai-pro files and behavior, including:
   - index.html
   - worker.js
   - model.json
   - training-data.json
   - training-config.json
   - training-report.json
   - generation-report.json
   - train.mjs
   - generate-examples.mjs
   - README and every file under .github/workflows/ and ESP32/
3. Copy the source into XTREE without deleting, modifying, or renaming the Ai-pro repository.
4. Do not omit large files. Verify file sizes and checksums where possible. If GitHub blocks a large-file transfer, stop and explain the exact issue; do not silently replace data with placeholders.
5. Inspect workflow YAML files for hard-coded repository names, branch assumptions, secrets, and unsafe permissions. Do not invent secrets or expose credentials.
6. Make a migration commit, then verify the files in XTREE against Ai-pro.

## XTREE product direction
- Keep the interface dark, modern, and responsive.
- Main visualization: a neural-network-inspired task map with purple nodes, yellow connections/particles, and labels/status.
- Show only real, observable tasks, subtasks, tool calls, agent roles, and results. Never claim to show hidden chain-of-thought or private model internals.
- No zooming. Support map-like dragging/panning and useful node details.
- Keep the chat near the bottom center.
- Show installed Ollama models based on actual API results, not hard-coded sample names.
- Add local Ollama integration. Default local endpoint: http://127.0.0.1:11434. Never expose this endpoint publicly.
- Clearly distinguish a local model from a cloud model. Do not use paid cloud providers unless the user explicitly configures them.
- Keep the old classifier separate from generative chat. It is not a ChatGPT-like LLM.
- Keep the ESP32 prototype in its own folder.

## Engineering rules
- Inspect before editing; make small, testable changes.
- Preserve existing working features unless a change is required and documented.
- Do not add fake demo activity to live mode. If a demo is added, label it clearly as DEMO.
- Do not put API keys, passwords, tokens, or private credentials in source control.
- Do not run destructive Git commands or delete source files.
- After each major change, run available tests/build checks and report what passed and what did not.
- Ask before any action that deletes data, changes remote repository history, or exposes a service to the internet.
