# The AI team

Several assistants and models contributed. Each has a written scope, and none may widen its own.

## Command hierarchy

| Tier | Who | Role | Limits |
|---|---|---|---|
| 1 | Cloud assistants, in order of preference: **Claude**, **Gemini**, **Microsoft Copilot**, **GitHub Copilot** | Reasoning, design proposals, multi-phase prompts, multi-file edits and deployment help. | Advisory. They do not run fleet operations or bypass Seravo-0's checks. |
| 2 | **Seravo-0** (local), helped by [**Seravo-0/2**](seravo-0.md#seravo-02-a-second-pair-of-hands) on the Windows hub | Central decision and dispatch. Chooses whether an approved job runs, records outcomes and reports incidents. | Fails closed on conflicts, unsafe targets, untrusted instructions and missing authorisation. |
| 3 | **Aider with a local Qwen2.5-Coder model** | Makes small, bounded code repairs that Seravo-0 requests. | No cloud dependency, no fleet-wide authority, no credential access. A repair is not accepted until checks and the diff are reviewed. |

## Other assistants and models used
- **[Jenny](jenny.md)** is the voice you speak to. She uses Seravo-0/2 and live checks, and has no authority of her own.
- **Claude Code**, **Codex** and **Continue** work inside the editor. Claude Code also set up the automatic archive of every prompt and reply. Code written by the other assistants is to be reviewed by Claude as usage limits allow.
- **Local models** run on two machines. The orchestrator has three sizes of Qwen2.5-Coder, a Llama 3 model, and the custom Seravo-0 model. The Windows hub has Seravo-0/2. Both Seravo models are told to stay within network management and not to invent commands.
- **LiteLLM** acts as a router between tools and models, and **Open WebUI** gives a chat front end to the local models.

## Sharing work between the two local models

Seravo-0 runs on the orchestrator, which has no graphics card. Seravo-0/2 runs on the Windows hub, which has a small one and read text 30 to 100 times faster in December 2026 tests. They write at a more similar speed. Long prompts therefore go to Seravo-0/2, and Seravo-0's model is kept for short prompts, unhurried reviews and as a backup.

![Which local model answers, and which one steps in](diagrams/model-sharing.svg)

[Sharing the thinking](ai-swarm.md) has the measurements and a version you can run on your own machines.

## Handoff rules
1. Exchange configuration as standard, minified JSON.
2. Label every code block with its language.
3. Use absolute file paths.
4. When passing a failure to the repair model, include the full stack trace and the exact failing command.
5. Name the acting agent and tier in every log line.

## Repair guardrails
- Refuses any target with uncommitted changes.
- Only `.py` and `.sh` files inside Seravo-0's own workspace are eligible.
- Cannot repair itself.
- Runs under a time limit and may not touch the secrets folder.
- Prompts are versioned like code, so a bad change is undone with a revert.
