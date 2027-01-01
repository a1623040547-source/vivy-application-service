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
