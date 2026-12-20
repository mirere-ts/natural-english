# Why the checkout page went down on March 14

At 09:12 on March 14, checkout requests began failing for about 18 minutes. The cause was a connection-pool limit I introduced in the previous day's release. This note records what happened, what we changed, and what is still open.

## A config typo cut the pool from 40 to 4 connections

The release changed the checkout service's database settings. One line set `DB_POOL_MAX` to `4` instead of `40`. That line was in a file I copied from the staging template, where four connections are enough. Staging never exercised more than three concurrent checkouts, so the tests passed.

## Errors spread slowly because retries hid the first failures

The first alerts came from the payment provider, not from our service. Their dashboard showed 502 responses, while our own metrics reported normal latency. Retries masked the problem: each failed request was tried three times, so the pool stayed busy and the queue grew.

We found the setting at 09:27. Restarting the service with the correct value cleared the queue within two minutes. No orders were lost. Eleven customers saw an error page and retried successfully.

## What we changed

- The deploy check now compares pool settings against the production minimum.
- The checkout dashboard shows pool saturation and retry counts on the same chart.
- A failed checkout now logs the pool size and the active connection count.

## Open question: should retries back off faster?

The current retry delay starts at 200 ms and doubles. That policy helped during the incident because traffic dropped while the service restarted. It also made the first failures harder to see. We have not decided whether to shorten the window; the next step is to replay the incident against two candidate settings.
