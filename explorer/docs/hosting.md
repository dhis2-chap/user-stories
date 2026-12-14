# Hosting the story explorer

The site is served at https://chap-sandbox.dhis2.org/user-stories/ and linked
from the [Sandbox homepage](https://chap-sandbox.dhis2.org/).

## Build and publish

[explorer.yml](../../.github/workflows/explorer.yml) runs on every push to `main`
that changes a story file, `editor.py`, `check_stories.py`, the explorer or the
workflow, and can be started by hand under Actions. It does, in `explorer/`:

```sh
pnpm install --frozen-lockfile
pnpm test
pnpm typecheck
NEXT_PUBLIC_BASE_PATH=/user-stories pnpm build
```

and then copies `out/` to the Sandbox. Pull requests run the same steps
without publishing. A failed test or build never reaches the publishing step, so
the site keeps the last good build. When several pushes come quickly, only the
newest is published.

Next.js uses `output: "export"`, `trailingSlash: true` and the build-time
`basePath`. The contents of `out/` go directly into `/mnt/data/www/user-stories/`.
No application server, DNS change or runtime image optimizer is required.
`/user-stories/deployment.json` records the commit and the Actions run that
built the site; the workflow checks it after publishing.

## Server and credential scope

The directory is owned by `deploy`, mode 755. Its dedicated ED25519 public key
has this restriction in `/home/deploy/.ssh/authorized_keys`:

```text
restrict,command="/usr/bin/rrsync /mnt/data/www/user-stories"
```

The private key is stored only in this repository's `CHAP_SANDBOX_SSH_KEY`
Actions secret. The workflow pins the Sandbox SSH host key, and the publishing
job runs no code from the repository. Rsync uses delayed updates and deletions
and public file modes, and can write only inside this directory. The key and
directory are documented in the private climate-sre host configuration.

For a host rebuild or key rotation, follow the
[Sandbox publishing guide](https://github.com/dhis2-chap/chap-sandbox/blob/main/README.md#publishing-something-new):
create the directory, authorize a dedicated restricted key, update the Actions
secret, and remove obsolete keys. Never commit a private key.

The Sandbox serves everything here publicly; the site contains only what is in
this public repository.
