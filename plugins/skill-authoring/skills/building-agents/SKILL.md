---
name: building-agents
description: How to design, build or review an AI agent (LLM + tools in a loop) around a frozen model, by improving the harness instead of the model. Use when asked to build an agent, an agentic workflow, a Claude Agent SDK / tool-use app, a multi-agent system, or to review or improve an existing agent's prompt, tools, memory, subagents, skills, guardrails or plugins.
---

# Building agents: frozen model, editable harness

Keep the model frozen. Improve the **harness**: "the code that determines what information to store, retrieve, and present to the model" (Meta-Harness, arXiv 2603.28052). Fine-tuning comes last, only when evals show the harness cannot close the gap.

Start with the simplest thing that works: one call → a workflow with fixed steps → an agent only for open-ended tasks whose steps can't be planned ahead.

## 1. Design the harness in five groups

Every piece belongs to one group. Check that each group is covered before writing code.

| Group | Pieces | Question it answers |
|---|---|---|
| Context | system prompt, tool descriptions, skills | What does the model see now? |
| State | memory, progress files, git | What survives between steps and sessions? |
| Control | the loop, step/cost limits, subagents | Who picks the next step, and when does it stop? |
| Checks | guardrails, tests, validation scripts, sandbox | How do we know an action is right and safe? |
| Extensions | the tools themselves, MCP servers, plugins | What can the agent do in the world? |

## 2. Never leave these out

- **The loop**: model → tool call → result back into context → repeat. Hard max steps, a budget, and a defined behavior when a tool fails (return the error to the model with `is_error`).
- **Context management**: compaction near the window limit, notes in a file outside the window, subagents that return only a summary, just-in-time loading (paths and queries, not whole files).
- **Evals**: a fixed task set with checkable outcomes, plus a held-out set never used while tuning.
- **Traces**: log every step (input, tool calls, results, tokens, latency) so failures can be read.
- **Tool design**: few focused tools, not one per API endpoint; unambiguous parameters (`user_id`, not `user`); short responses with pagination/filtering/truncation; error messages the model can act on; descriptions written as for a new hire.
- **Sandbox and least privilege**: only the tools the task needs, narrowest scope, code runs in a container/VM, human confirmation before irreversible actions (delete, send, pay, deploy).

## 3. Improve with the eval loop

1. Run the agent on the eval set, keep full traces.
2. Read the traces, not just the score.
3. Change **one** thing.
4. Re-run. Keep the change only if the score rose; otherwise revert.
5. Check the held-out set at the end.

Look at structure before prose: in the Agentic Harness Engineering ablation (arXiv 2604.25850) gains came from tools, middleware and long-term memory; editing the system prompt alone did not help. Before rewriting the prompt again, fix the tools, the memory and the checks.

## 4. Long-running agents (many sessions)

From Anthropic's "Effective harnesses for long-running agents":
- A first session with its own prompt sets up `init.sh`, a progress file and a first commit.
- A JSON feature list, all items failing; the agent may change only the status field.
- One feature per session, ending in clean code and a descriptive commit.
- End-to-end tests the way a user would run them (browser), not only unit tests.

## 5. When the agent edits its own harness

- It never edits its own guardrails, permissions or eval set.
- Every self-edit (skill, memory, prompt) passes the same eval set as a human edit.
- Changes to permissions, sandbox or plugins need human review.
- External plugins/MCP servers are third-party code: pin versions and read them before installing.

## Review checklist (use when reviewing an agent design)

- [ ] All five groups present, each piece in exactly one group
- [ ] Loop has max steps, budget and tool-error handling
- [ ] Context strategy for long sessions
- [ ] Eval set + held-out set exist and run on every harness change
- [ ] Traces are logged
- [ ] Tools are few, focused, token-efficient, with clear errors
- [ ] Sandbox, least privilege, human gate on irreversible actions
- [ ] Agent cannot edit its own guardrails or evals
- [ ] Plugins pinned and reviewed

Sources: anthropic.com/research/building-effective-agents, anthropic.com/engineering/{writing-tools-for-agents, effective-context-engineering-for-ai-agents, effective-harnesses-for-long-running-agents}, arXiv 2603.28052, arXiv 2604.25850. Longer write-up: https://mnmz81.github.io/loom/en/posts/ai-agent-harness/
