# KOKORO LOTTERY: community JSON feed sync

This workflow fetches six public JSON endpoints advertised by tk030-lotto/lotto-data-hub:
Loto6, Loto7, Mini Loto, Numbers3, Numbers4 and Bingo5.

It saves raw snapshots under `data/provider_raw/` and a status report at
`data/provider_sync_status.json`. It does NOT call this source official, does NOT
bypass Mizuho's HTTP 403, and does NOT merge unverified data into the app's verified
draw database. The next step is to inspect the actual JSON schema, validate records,
check the data license/terms, and match samples to official results.

Upload the included `.github/workflows/provider-sync.yml`,
`scripts/fetch_provider_json.py`, and `README-PROVIDER-SYNC.md` to the repository.
Do not delete the existing official workflow or app files.

Run it from Actions > KOKORO LOTTERY provider sync > Run workflow.
