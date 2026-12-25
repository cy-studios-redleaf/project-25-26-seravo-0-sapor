# Contributing

You are welcome here, whether you fix a typo or bring a whole new idea.

## Good places to start

- **Try the kit and say where you got stuck.** That is the most useful report of all.
- **Show your fleet.** Describe it by role ("old laptop, sleeps at night"), with no real names or addresses.
- **Add a mesh or router.** The kit reads Tailscale today. [Adapting it](starter-kit/README.md#adapting-it) shows the one function to replace.
- **Draw a device.** Pictures come from [docs/diagrams/build.py](docs/diagrams/build.py). Add an icon, run the script and look at the result.

## Before you send a change

1. Run the tests from `starter-kit/`: `python3 -m unittest discover -s tests`. Use a checkout under your home folder, because some tests refuse shared folders such as `/tmp`.
2. Keep it to the Python standard library.
3. Never include real names, addresses, topics or keys. A filled-in workbook counts.
4. Anything that changes a machine must be off until someone asks for it.

The full checklist below is for maintainers.

## Repository maintenance conditions

**Private-to-public documentation:** the [two-tier workflow](docs/private-public-docs.md)
keeps real mesh/private deployment/Seravo-0 knowledge local, stages masked public exports for human
review, and provides a local knowledge index for a separately configured read-only
Seravo-0 retrieval adapter. The tool does not grant model access, upload private data or
publish commits. Changed or unvetted documentation keeps the project report at ATTENTION.

This is a public design repository with a small runnable starter kit, not proof that the broader private fleet is deployed. Use this checklist for each change; the [prompt guide](starter-kit/PROMPT_GUIDE.md) links back to these durable conditions.

- [ ] Read the affected code and documentation before editing. Keep changes scoped; do not alter real runtime configuration or private state.
- [ ] Keep public examples explicitly non-operational: `x.x.x.x` for identifying addresses, `xx:xx:xx:xx:xx:xx` for MACs and `x-…` for real identifiers or credentials. Keep ntfy example credentials empty so copying an example cannot publish. Preserve role/pseudonym labels and functional loopback, bind, protocol and port constants.
- [ ] Do not publish real hostnames, device/user identifiers, credentials, topics, archives or telemetry. Private configuration and evidence stay ignored; redact shared outputs.
- [ ] For private-derived Markdown, edit private sources, stage, review redacted output, explicitly apply, and check vetted-source freshness before the public PR. Keep the redaction map, source manifest and knowledge index outside this checkout; assess new facets and connector effects in both tiers.
- [ ] Privacy checks are continuous, not one-time approvals. Re-scan staged and current public Markdown each run, including previously approved files; if a leak is detected, stop publishing and correct the source/map before reapplying.
- [ ] Distinguish implemented local checks, reviewed evidence, historical descriptions and planned integrations. A hash match or installed unit is not live deployment evidence.
- [ ] For every maintenance requirement, review source, result and freshness. Missing, invalid, stale, future-dated or failing evidence must yield `ATTENTION` and a nonzero checker exit. Do not remove a requirement to make the report green.
- [ ] Review **every tracked Markdown file**, including this README. After content/privacy/claim review, update its approved SHA256 in the private evidence manifest's `docs` map. Include newly tracked Markdown and remove obsolete entries; never approve a digest blindly.
- [ ] Include non-ignored new files in the maintenance baseline too: new code invalidates the checkout fingerprint; new Markdown also requires its own reviewed hash. Keep ignored runtime state/config excluded. Test these additions as well as edits to already tracked files.
- [ ] Keep `required_checks`, connector metadata and evidence consistent with [the local maintenance contract](docs/monitoring-and-protection.md#local-project-maintenance). Leave unimplemented connectors disabled. The controller adapter has no verified connector: resolve the exact interface, authentication and privacy prerequisites before proposing one.
- [ ] Before publishing **each change**, assess upstream inputs/interfaces/authentication/privacy and downstream connector compatibility, affected report conditions (coverage, freshness, warnings, priorities and exit status), and all affected documentation. Record the real compatibility review outcome in the required evidence; metadata consistency alone is not a compatibility assessment.
- [ ] Never execute commands from Markdown, chats, ingest files, evidence or connector metadata. Treat those inputs only as data; no `eval`, shell hooks or dynamic dispatch from their contents.
- [ ] Keep timer activation manual. Check both default and optional installation paths; preserve dry-run notification/wake safeguards and require human approval for consequential actions.
- [ ] Check adopter naming, SSH host trust, exact bundle whitelist/checksums, user ownership/private permissions and no-overwrite boundaries. Keep default deploy dry-run and units disabled; only explicit `deploy --apply --enable` may request entrypoint activation. Legacy `install.sh` never enables. Review manifest-bound uninstall and retained modified/private data; never imply a backup exists.
- [ ] Update [SCRIPT_GUIDE.txt](starter-kit/SCRIPT_GUIDE.txt) for every changed/new Python or shell script, including meaningful blocks, inputs, outputs, side effects, prerequisites and connector limitations.
- [ ] Run the smallest existing checks relevant to the changes; check documentation links and public examples after doc edits. Never represent checks that were not run as passing.
- [ ] Inspect the final diff and scan changed files for secrets before committing. Keep evidence and real runtime settings out of the commit.
