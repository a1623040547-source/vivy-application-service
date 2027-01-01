# Vivy Application Service

Portable read-only Skill for public RSS 2.0 and Atom snapshots. The checked-in release is a synthetic example. No account, server, background job or host patch is required.

Build in a new directory from UTF-8 feed files you may use and distribute. Review the resulting package before installation. Titles and links are untrusted public data. Never supply private feeds, credentials or user preferences.

```sh
python3 feed.py out 1.0.0 science=tests/fixtures/science.xml arts=tests/fixtures/arts.xml
```

Call active `application_service` with action `run`, name `sources`, and empty args. Pass one returned ID as `{"source":"science"}` to `headlines`. API 1 returns source, status and up to eight title/HTTPS URL pairs. A missing or incompatible service must not be silently substituted. A broken feed may be unavailable alongside working feeds. Snapshot changes require a new package version. Required dependencies use Vivy's exact pins.

The optional example in `examples/news.cjs` consumes the active dispatch interface and renders a local HTML snapshot. Source visibility is page-local. Disabling the service blocks new reads. Refresh to replace the rendered copy. Previously delivered snapshots and rollback history are not erased. The example requires a caller to dispatch and publish through Vivy's existing tools. It does not add a WebView bridge.

## Verification

Run `python3 -B tests/verify.py /path/to/Vivy /path/to/json.jar` with JDK 17+ and Node. An optional third argument names an existing directory for synthetic pages. The host catalog and worker run unchanged with simulated device transport. Use `python3 -B tests/trace.py RUN PAGES` on an isolated News trace to verify publication and readback separately from UI inspection.

## Android 1303

In Skill Creator, inspect this repository at tag `v1.0.0` and pin the resolved commit and inspected digest for `install_data`. Require `id=application_service`, `dataOnly=true` and `hostChanges=false`. Example active call:

```json
{"namespace":"application_service","action":"run","args":{"name":"headlines","args":{"source":"science"}}}
```

Disable the package under Skill Creator → Installed skills and sources. Cancel scheduled work separately by its schedule ID. Scheduling needs an authorized connection. A refresh must check availability again and compare the current News revision before writing. It does not fetch new articles from the internet. Updating a page can leave the previous version available for rollback.

For the isolated Android trace run `python3 -B tests/phone.py RUN` on the local evidence directory. The test used real public installation, Skill dispatch and Android jobs with a controlled model and a desktop page renderer. It checks cancellation and two one-shot jobs, not long-term periodic delivery. Keep device traces and connection details outside this repository.

## Local reader · Vivy 1305+

Install the pinned data Skill above. Use the unchanged contents of [news.html](examples/news.html)
as the HTML argument of vivy_application create (id news_actual, name News).
Open Applications → News. The page holds no headlines. Its local token requests
headlines for arts and science from application_service 1.0.0 on each open.
The installed JSON tools produce an ephemeral UTF-8 data asset. No desktop renderer,
network calls, model or background timer participates in reading. The feeds are fixtures,
not live subscriptions. Replace the pinned version and test the schema before changing provider.
Bits 0 and 1 hide arts and science respectively on this device. Retain their meaning on
page updates. Changing the reader title preserves these flags. Removing News clears them.
Turning the Skill off leaves the package on disk but returns no articles to the reader.
Run python3 -B tests/local_view.py RUN against the isolated Android upgrade trace.
