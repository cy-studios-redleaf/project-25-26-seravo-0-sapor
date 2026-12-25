# Current status

**Written 25 December 2026.** This page summarises the private deployment by role. It is a dated description, not live evidence, and none of it is installed by the public [starter kit](../starter-kit/README.md).

## At a glance

| Area | State | What was checked |
|---|---|---|
| Fleet monitoring and phone alerts | Running | Scheduled jobs run on the orchestrator. Alerts that cannot be delivered are kept and retried. |
| Review page (Approve, Deny, Dismiss) | Running | A real press from a desktop browser was recorded. Phone and tablet presses are not yet verified. |
| Review queue | Running | Repeats are grouped: an old queue of 976 items became 95. |
| Local knowledge | Running | The hub model passed all 14 questions in a small test set. |
| Spoken questions | Running | Confirmed by the owner. The assistant can still invent reasons that are not in its notes. |
| Backup voice model | Running | One test question was answered in about 13 seconds. It has no access to fleet records. |
| Cable-first Wi-Fi | Running on two machines | Simulated only. |
| Wi-Fi self-repair on laptops | Ready, not switched on | Rehearsed with stand-in commands. |
| Spoken commands, browser automation | Planned | Nothing built. |

## How the parts fit today

```mermaid
flowchart TB
    subgraph People["People"]
        Phone["Phone and tablet"]
        Voice["Voice device"]
    end
    subgraph Core["Orchestrator"]
        Mon["Monitors and scheduled jobs"]
        Review["Private review page"]
        Know["Knowledge and archive"]
        Slow["Local models, no graphics card"]
    end
    subgraph Hub["Windows hub"]
        Talk["Voice service"]
        Fast["Local model, small graphics card"]
    end
    Laptops["Linux laptops"] -- health reports --> Mon
    Net["Network controller"] -- read-only polling --> Mon
    Mon -- alerts --> Phone
    Phone -- decisions --> Review
    Voice --> Talk --> Fast
    Talk -- looks up notes --> Know
    Talk -. backup .-> Slow
```

## Lessons from this month

- **Check for a block before restarting the router.** One machine's Wi-Fi failures were caused by a block on the network controller. Removing it fixed that machine at once. Other reconnection problems are still open.
- **Publish less often.** The status feed once committed every two minutes, which buried the project's real history. The publisher is now limited to once an hour.
- **Give slow hardware its own time limit.** Reviews on the machine without a graphics card failed regularly because they shared a limit chosen for the faster one.

## Known limits

- Status labels in older pages are historical unless this page says otherwise.
