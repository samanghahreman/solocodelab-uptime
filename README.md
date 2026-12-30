# solocodelab-uptime

External uptime check for [solocodelab.com](https://solocodelab.com/). GitHub Actions (scheduled every 15 minutes, though GitHub often runs it hours apart) checks the site, the chat health endpoint and the API from outside the server, and sends a phone notification (ntfy) only when something goes down, stays down (hourly reminder) or comes back.

- Logic: [`check.py`](check.py) (standard-library Python)
- Schedule: [`.github/workflows/uptime.yml`](.github/workflows/uptime.yml)
- Keep-alive: if the last commit is older than 20 days, a run commits `heartbeat.txt` so GitHub does not disable the schedule
- Test: run the workflow by hand with `test` ticked
- Secret: `NTFY_TOPIC` (repository secret; never in the code)

No personal data is collected; only public URLs are requested.
