# Current status

**Written 25 December 2026.** This page summarises the private deployment by role. It is a dated description, not live evidence, and none of it is installed by the public [starter kit](../starter-kit/README.md).

## At a glance

| Area | State | What was checked |
|---|---|---|
| Fleet monitoring and phone alerts | Running | Scheduled jobs run on the orchestrator. Alerts that cannot be delivered are kept and retried. |
| Review page (Approve, Deny, Dismiss) | Running | Real presses from a desktop browser and the phone were recorded. The tablet is not yet verified. |
| Review queue | Running | Repeats are grouped: an old queue of 976 items became 95. |
| Local knowledge | Running | The hub model passed all 14 questions in a small test set. |
| Equipment facts by voice | Running | Model, serial and firmware checked against the live records in a rehearsal on the hub. The spoken "Which one?" reply is not yet confirmed by ear. |
| Network use, connections and satellite link by voice | Running | Seven questions rehearsed on the hub against live data. Not yet confirmed by ear. |
| Reconnecting a device by voice | Running | Both routes rehearsed on real devices: a Wi-Fi floodlight left and returned, and a home-automation link came back. The television itself has not been reconnected this way yet. |
| Lights by voice | Running | One light was dimmed and restored for real, and read back each time. Asked by typing on the hub, not yet by voice. Switching off has only been tested with stand-ins. |
| Home hub: dashboard, live fleet values, nightly encrypted backup | Running | Values arrive every few minutes. The first backup was copied off the machine, then restored into a sealed copy with no network: links, devices and history all came back. |
| Private address for the home hub | Running | Opens over the mesh with a valid certificate. The phone can reach the address, and the hub's direct port stays closed to it. The phone is signed in, with alerts, an app lock and home-screen widgets. |
| Jenny inside the home hub | Running | She answers there by text, and recorded speech was understood. Not yet confirmed with a live voice on the phone. |
| Holiday colours for outdoor lights | Built, waiting for lights | Dates checked for two years. The colour lights are not linked yet, so it has never run on a real one. |
| Spoken questions ([Jenny](jenny.md)) | Running | Confirmed by the owner. She now repeats the question and gives a time; this was tested on the hub, not yet confirmed by ear. She can still invent reasons that are not in its notes. |
| Seravo-0/2 sharing the work | Running | Completed 849 of 1,095 read-only checks in 30 days. Spoken questions do not yet go ahead of long jobs. |
| Backup voice model | Running | One test question was answered in about 13 seconds. It has no access to fleet records. |
| Cable-first Wi-Fi | Running on two machines | Simulated only. |
| Wi-Fi self-repair on laptops | Ready, not switched on | Rehearsed with stand-in commands. |
| Spoken commands, browser automation | Planned | Nothing built. |

## How the parts fit today

The [title page](../README.md#meet-the-fleet) shows the fleet as it is connected today. See also the [live notification stream](https://cy-studios-redleaf.github.io/project-25-26-seravo-0-sapor/) and [more diagrams](illustrations.md).

## Lessons from this month

- **Check for a block before restarting the router.** One machine's Wi-Fi failures were caused by a block on the network controller. Removing it fixed that machine at once. Other reconnection problems are still open.
- **Match devices by hardware address, not by name.** Two dozen lights and plugs had half-finished names, and one floodlight was listed as a plug. Reading each address from the maker's app and matching it to the network list settled all 24.
- **Try the real thing once.** The voice rename command had passed its tests with a stand-in, but the real controller refused it. The first real rename found the fault.
- **Change access rules in small steps.** Save an exact copy, add one rule with its own tests, read the preview, then check from the device itself.
- **Publish less often.** The status feed once committed every two minutes, which buried the project's real history. The publisher is now limited to once an hour.
- **Give slow hardware its own time limit.** Reviews on the machine without a graphics card failed regularly because they shared a limit chosen for the faster one.

## Known limits

- Status labels in older pages are historical unless this page says otherwise.
