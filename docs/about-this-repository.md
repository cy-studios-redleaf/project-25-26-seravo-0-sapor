# What this repository is, and is not

It is a public design with a small kit you can run. It is **not** proof that the private fleet works, and it is not a copy of it. Pages describe roles, such as "hub" or "scout", never real machines.

## What is public and what is withheld

Anything that could help someone attack the real network is left out on purpose.

| Layer | What is public here | What is withheld |
|---|---|---|
| Hardware | Vendors and product families by role: Dell Precision laptops, Dell OptiPlex micro-PCs, a TP-Link Omada network stack, a GL.iNet portable router, a planned TP-Link backup portable router with a cellular hotspot, Samsung Galaxy and other Android devices, Windows PCs, IoT devices | `[REDACTED: exact models, specs, serials]` |
| Addressing | That servers, workstations, IoT and guests sit on separate segments | `[REDACTED: ranges, VLAN IDs, address plan, MAC addresses]` |
| Mesh overlay | An encrypted overlay joins every client, with the LAN preferred when available | `[REDACTED: provider config, route lists, ACL rules]` |
| Access control | Four access tiers, least privilege | `[REDACTED: tags, keys, credentials]` |
| Storage | A write-once long-term vault, reached over a dedicated direct link | `[REDACTED: paths, shares, mount layout]` |
| Remote access | Remote clients can reach the mesh | `[REDACTED: ports, services, exit points]` |
| Telemetry | Five-minute client heartbeats, push alerts to phones (ntfy) | `[REDACTED: endpoints, scripts, schedules]` |
| Software versions | Which categories of software are used | `[REDACTED: versions, configs, hostnames]` |

Logs, raw transcripts and story details are also left out.

## What the starter kit really does

- **Evidence-based active project monitoring:** [project_monitor.py](../starter-kit/src/project_monitor.py) checks local file fingerprints, reviewed Markdown hashes and manually supplied check/connector evidence. [daily_status.py](../starter-kit/src/daily_status.py) reports project health, last successful check, pending/failed checks, documentation review needs and connector prerequisites. Missing, stale or invalid evidence means attention, never `ALL GREEN`.
- **Safe adopter entrypoint:** standard-library [fleetctl.py](../starter-kit/fleetctl.py) supplies `init`, `check`, `connect`, `deploy`, `status` and manifest-bound `uninstall`. Follow the [adoption how-to](../starter-kit/README.md#safe-adopter-workflow): choose names/roles/node and private destination, verify SSH host trust out of band, inspect the default dry-run checksum manifest, then explicitly apply. No root/sudo/password automation, forwarded SSH agent, automatic TOFU, private-file transfer by default, live WoL or connector activation. Review the [threat model](monitoring-and-protection.md#adopter-threat-model); checksums establish integrity, not authenticity.
- **Recurring completion conditions:** every fix or addition must assess affected docs, report conditions, upstream/downstream connector compatibility, privacy masking and actual test results before publishing. Record genuine outcomes against the current fingerprint; follow the [repository checklist](../CONTRIBUTING.md#repository-maintenance-conditions) and [evidence contract](monitoring-and-protection.md#required-evidence-and-status). The monitor does not run tests or make repairs from ingested content.
- **Connector lifecycle:** distinguish **planned / blocked / implemented / verified** using the [maintenance policy example](../starter-kit/config/maintenance.example.json) and explicit prerequisites. Implementation is not verification. The controller adapter remains planned and disabled: no verified interface or publishing connector was found; [interface, authentication, privacy and approval gates](monitoring-and-protection.md#controller-connector) remain outstanding.
- **Public privacy and script guidance:** identifying examples use non-operational x-placeholders such as `x.x.x.x`, `xx:xx:xx:xx:xx:xx` and `x-host`; replace them only in private runtime configuration. Validation rejects configured placeholders before traffic. Functional loopback/bind addresses and protocol values remain meaningful constants. [SCRIPT_GUIDE.txt](../starter-kit/SCRIPT_GUIDE.txt) explains each script's blocks, inputs/outputs, side effects and prerequisites.
- **Operation, not deployment:** the [hourly project timer](../starter-kit/systemd/fleet-project.timer) and [daily timer](../starter-kit/systemd/fleet-daily.timer) are supplied but not enabled. Monitoring recurs only after operator configuration and manual activation; evidence still needs genuine refresh. Downloading the repository installs nothing.

## Layout

```
README.md            the story, start here
CONTRIBUTING.md      how to help, and the maintenance checklist
docs/                one page per topic; diagrams/ holds the pictures and the script that draws them
starter-kit/         the part you can run
archive/             empty folders: real session notes are never tracked
```

## Logos in the pictures

Logos show which system or maker's equipment is in use. They belong to their owners, who have not endorsed this project. The drawings are simplified, and the logo shapes come from [Simple Icons](https://simpleicons.org).
