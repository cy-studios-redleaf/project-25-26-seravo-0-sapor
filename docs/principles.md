# Design principles

1. **Local first.** Seravo-0, its repair model and its data stay on the network's own hardware. Cloud assistants may advise, but they never run operations or see the live network.
   - **Long-term direction.** The aim is data sovereignty: network state, address plans and creative material are processed on local hardware, not on third-party servers. Cloud assistants are still used today as advisers, so full independence is a goal, not a finished fact.
   - **Offline resilience.** The mesh is designed to keep working if the internet uplink fails. The local orchestrator should still be able to isolate threats, tune Wi-Fi roaming and run local AI jobs with no upstream connection. The fully local planning fallback is on the [roadmap](roadmap.md).
2. **Human in the loop.** The AI proposes, a person approves. Consequential actions are never automatic. Small, limited steps, such as asking a weak Wi-Fi device to reconnect, may run on their own.
3. **Fail defensively.** The security edge is allowed to fail closed. A blocked device is better than an exposed network.
4. **Separation of concerns.** The creative node is kept apart from the security nodes, and each can back the other up without sharing data by default.
5. **Least privilege.** Four access tiers, and mobile devices never route for the network.
6. **Idempotent scripts.** Every deployment script can be run twice safely. A "golden standard" set of scripts keeps every client consistent.
7. **Self-healing, with limits.** Clients are meant to update themselves and restart their own tunnels, but not to change policy on their own.
8. **Lasting memory.** Long-term logs are added to, not edited. Write-once storage is a goal, not yet enforced.
9. **Roles, not names.** Every client has a role. Hardware can change without the design changing.
10. **Read facts, do not recall them.** Model, serial number, firmware, address and status come from the live record. An AI may explain them but never supply them from memory.
11. **Ask which one.** When a request fits several devices, the system lists them and waits for a choice.
12. **Confirm and give a time.** Before work that takes more than a moment, it says what it understood and how long it should take.
