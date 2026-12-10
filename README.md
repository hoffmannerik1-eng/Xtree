# XTREE

XTREE is the next version of the experimental AI project in `Ai-pro`.

## Goals
- Preserve the existing Ai-pro browser interface, worker, classifier model, training data, training scripts, reports, ESP32 prototype, and GitHub Actions.
- Evolve the interface into a dark, neural-network-style activity map. Nodes must represent real tasks, tools, agents, and results—not fabricated neural activity.
- Add a chat interface and show the selected Ollama model and truthful runtime status.
- Connect to a local Ollama server for model inference. Do not silently fall back to a paid hosted provider.
- Keep secrets out of the repository.

## Migration status
The XTREE repository has been initialized. The full Ai-pro source migration still needs to be performed from a local Git checkout. Keep `Ai-pro` unchanged as the backup until migration and verification are complete.

Source repository: https://github.com/hoffmannerik1-eng/Ai-pro

## Local development
1. Install Git, Node.js (LTS), and Ollama.
2. Clone this repository.
3. Use Claude Code through Ollama from the project directory with `ollama launch claude`.
4. Follow `CLAUDE.md` before making changes.

## Important
The original Ai-pro neural network is a small intent classifier, not a general-purpose generative language model. Use Ollama for conversational generation; retain the classifier as a separate legacy capability until its role is reviewed.
