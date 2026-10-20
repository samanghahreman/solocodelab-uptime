# solocodelab-uptime

External uptime check for [solocodelab.com](https://solocodelab.com/). Every 15 minutes GitHub Actions checks the site, the chat health endpoint and the API from outside the server, and sends a phone notification (ntfy) only when something goes down, stays down (hourly reminder) or comes back.

- Logic: [`check.py`](check.py) (standard-library Python)
- Schedule: [`.github/workflows/uptime.yml`](.github/workflows/uptime.yml)
- Secret: `NTFY_TOPIC` (repository secret; never in the code)

No personal data is collected; only public URLs are requested.
