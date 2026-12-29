# Contributing

Thanks for your interest. This is the public home of the Studay FM hobby radio
project. It also contains the early one-command Docker demo while a generic
build-your-own AI radio station is prepared as a separate repository.

## Ground rules

**No unlicensed real-person references or impersonation assets.** Do not commit,
or add config that ships, a real person's voice reference without explicit
permission and a documented right to redistribute it. Presenters here are
fictional personas; private reference-conditioned voices are something each
operator supplies and reviews for their own deployment. PRs that add unsupported
source clips will be closed.

**Nothing private.** No secrets, API keys, passwords, private IP addresses, or
absolute home paths. `scripts/scrub.sh` enforces this and runs in CI. Run it
before you push:

```sh
bash scripts/scrub.sh
python3 -B scripts/test_scrub.py
python3 scripts/check-docs.py
```

CI runs the generic checks without access to private identifiers. Before
publishing, maintainers must also set `STUDAYFM_SCRUB_FILE` to the path of a
restricted UTF-8 file **outside** the checkout. Use one literal per line for
names, account IDs, hostnames, private paths and agent aliases. Blank lines
are ignored. Matching is case-insensitive; short alphabetic terms (up to
three characters) match whole words so longer project names still work.

```sh
bash scripts/scrub.sh --require-private
```

Use trusted code for this pass. Never attach the file to a PR, share it with
fork workflows or paste its contents in a failure report. Inspect images,
media tags, commit messages and PR descriptions separately. Use the GitHub
noreply address shown in your account settings for both author and committer;
configure the identity locally for this repository, not globally.

**House style: no em dashes.** Use commas, colons or parentheses. The scrub
script also fails on em and en dashes.

## Developing

The runnable contribution surface is currently the Docker demo. To work on it:

```sh
cp .env.example .env
docker compose up --build
```

- Music-only or hosted talk is controlled by `config.yaml` (`talk.enabled`).
- The playout is Liquidsoap (`stack/playout/radio.liq`). If you change it, it is
  worth a local `liquidsoap --check`.
- The DJ pipeline is `stack/dj/dj_stock.py`; the voice contract is documented at
  the top of `stack/tts/server.py`.
- Keep the demo runnable with **no GPU, no LLM and no accounts**: built-in
  defaults (seed tracks, canned lines, espeak) must keep working, with the real
  services (ACE-Step, an LLM, Chatterbox) as opt-in swaps.

## Pull requests

- Keep the demo booting: CI runs `docker compose up` and checks the stream. Make
  sure `bash scripts/scrub.sh` passes.
- Describe what you changed and how you tested it.
- One focused change per PR where you can.
