# Roadmap: clients to come

Maintenance now has a [read-only local repository/evidence checker](monitoring-and-protection.md#local-project-maintenance); it does not implement the wider integrations below. **The controller adapter remains planned and disabled** because no verified connector was found: exact interface, authentication and privacy prerequisites are still missing.

Status per client is in [fleet-clients.md](fleet-clients.md). This page groups what is still to build.

The order of work is on the [title page](../README.md#what-is-real-and-what-is-next): a safe core, then services people use, then future goals.

Work follows this order.

## Finished in December 2026 (private deployment)
- **Spoken questions** to [Jenny](jenny.md), answered from reviewed fleet knowledge.
- **Automatic conversion** of saved chats and notes into searchable local knowledge.
- **Quieter review queue**, with repeats grouped, and a repaired review page.
- **Exact answers by voice** about equipment, network use, connections and the satellite link.
- **Reconnecting a device by voice,** after a spoken yes. See [Jenny](jenny.md#reconnect-a-device).
- **Switching and dimming lights by voice.** See [Jenny](jenny.md#switch-the-lights).
- **A home hub** with a dashboard, live fleet values, music, holiday colours and a nightly encrypted backup. See [home automation](future-integrations.md#home-automation-control).
- **[RJ45 client link](https://github.com/cy-studios-redleaf/rj45-client-link):** the cable rescue procedure, published as its own guide.
- **Cable-first Wi-Fi rule** on two wired machines (real cable pull still to be tested).

Details and limits: [current status](current-status.md).

## In progress
- **Wi-Fi self-repair** on the laptops: written and rehearsed, not yet switched on.
- **Sharing the two local models:** [Seravo-0/2](seravo-0.md#seravo-02-a-second-pair-of-hands) already takes the long reading. Next, a spoken question should go ahead of long background jobs.
- **Clearer notification wording** and one daily summary.
- **Golden master laptop fleet:** reconditioned Dell laptops stamped from one image and one idempotent install script.
- **[Jenny](jenny.md) answering to "Jenny" or "Seravo":** needs a trained listening model for each name.
- **Jenny with Home Assistant:** reloading a lost link and switching lights both work. Next, she becomes an assistant inside the home hub, so the phone's own assistant button can reach her.
- **The home hub on the phone:** a private address works; sign-in, widgets, notifications and an app lock come next.
- **More devices in the home hub:** outdoor colour lights and plugs, thermostat, cameras and the television. Each is waiting for its maker's sign-in or a safe network route.
- **Remote desktop access** to clients, with a LAN-first, mesh-fallback path.
- **IoT onboarding:** fixing join problems on one segment.

## Further integrations (idea stage)
Details in [future-integrations.md](future-integrations.md): a second LLM (Seravo-1), asking for live data by voice, voice and speech-to-text, home-automation control, media capability, a weather station, LiDAR presence sensing, solar and utilities monitoring, and wider IoT plans (onboarding checklist, behaviour baselines, lifecycle tracking, quarantine).

## Planned clients
- **Edge enforcer in line:** a Dell OptiPlex micro-PC (candidate) with dual-uplink (satellite plus cellular) firewall, intrusion prevention, DNS filtering, transparent proxy, mirror telemetry, a fail-closed bypass cable and audible alarms.
- **Backup portable router with cellular hotspot:** a second portable router (TP-Link) paired with a cellular hotspot, kept as a standby uplink for when the satellite service has problems. Adds an uplink-health probe, automatic failover testing and a push report. Exact model and plan `[REDACTED]`.
- **Controller migration:** the network controller moves into a container on the edge enforcer, with audible hardware-level alarms for physical intrusion.
- **Long-term archivist machine:** a dedicated machine on its own isolated direct link, so the orchestrator has a fallback if its own drive fails.
- **Internal auditor:** a small CPU-only model that reviews sandbox logs weekly.
- **Creative and failover node:** a second LLM that takes over if the orchestrator loses its heartbeat.
- **Burst compute orchestration:** asleep-by-default spare nodes that the orchestrator wakes over the network (Wake-on-LAN) for heavy local LLM inference, then lets sleep again when the queue clears.
- **Mobile quarantine buffer:** a retired Samsung Galaxy phone that scans files before they reach the orchestrator.
- **Credential vault:** recovers a wiped or compromised client and reissues its cryptographic identity. Reissue stays behind a human approval until the process has proved itself.
- **Autonomous node provisioning ("insta-join"):** a new edge scout bootstraps itself into the mesh using a pre-approved, tagged, single-purpose join key, after the human has confirmed its host-key fingerprint. Applies to new fleet nodes and the repeat-build laptop.
- **Status HUD or touchscreen display** with an audible alarm.
- **Remote-desktop wall:** one screen showing every client session.

## Planned behaviour
- **Spoken commands** such as opening a music player on a named computer. Lights already work, and so does reconnecting a device after a spoken yes. Wider network changes would still need approval on the phone.
- **Browser automation** on every client.
- **Autonomous fleet behaviour:** clients update themselves, send thermal telemetry, and restart their own tunnels.
- **Full-disk encryption and wake-on-LAN** on every client, with a standard weekly update window.
- **Token budgets and resource limits** for the orchestrator's model.
- **Honeypot segment, tarpit and quarantine playbooks:** practised in a dry-run simulation, not yet applied.
- **WAN-isolated planning:** a fully local fallback so the orchestrator can plan and repair with no internet.
- **Voice ingestion (idea):** dictated voice notes, field commands and spontaneous creative notes transcribed locally, then pushed into the ingest queue and archive like any saved chat. Once archived they would be indexed into the vector memory, so spoken context can be recalled in later terminal sessions. Not built yet; no audio leaves the network by design.
- **Bigger local models:** more RAM and fast storage.
- **Physical security and mobile machines (idea):** LiDAR and local CCTV events, a geofence, and controlled robot vacuums, lawn mower and, last of all, a drone. Observation only, with approval each time, a hard geofence on the machine itself, and a manual override. See [future-integrations.md](future-integrations.md#physical-security-geofencing-and-mobile-machines).
- **Memory upgrade through collaboration (planned):** the orchestrator is a laptop-class machine, so its memory is DDR4-2400 laptop (SO-DIMM) RAM. The plan is to source spare modules together with a collaborator on the project rather than buy new. More RAM lets the orchestrator hold a larger local model and more of the vector memory at once. Before any swap: match the speed, capacity and module type the machine supports, test the modules, and note that a mixed-speed pair runs at the slower speed. Open: how much RAM the machine can take, and which modules are on hand.
