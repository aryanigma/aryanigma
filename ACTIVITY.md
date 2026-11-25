# Activity setup

The README shows **one all-time total of GitHub-attributed commits** from public and authorized private repositories. Its contribution snake begins on January 1 of the current year. Public output contains the total and contribution days. Repository names, commit messages, and SHAs stay private.

1. Sign in as `aryanigma` and create a [classic personal access token with `read:user`](https://github.com/settings/tokens/new?scopes=read%3Auser&description=Profile%20activity). If a private organization requires SSO, authorize the token under that organization’s policy.
2. Save it as `PROFILE_ACTIVITY_TOKEN` under [this repository’s Actions secrets](https://github.com/aryanigma/aryanigma/settings/secrets/actions). Keep the owner token in this repository only.
3. With the workflow on `main`, run **Refresh profile activity** from the [Actions tab](https://github.com/aryanigma/aryanigma/actions). It also runs on pushes to `main` and is scheduled every 15 minutes. GitHub indexing and workflow queues can delay visible updates.

The owner token reads data. GitHub’s automatic repository token publishes changed SVGs to `profile-data` using the `github-actions[bot]` author. The refresh job leaves `main` and the README untouched. With no owner token, the first run can bootstrap a signed-out preview. Later failures preserve the last published images.

## Refresh when another repo receives a push

For repositories where you want push-triggered refreshes, add a fine-grained token with **Actions: write** scoped to `aryanigma/aryanigma` as that repository’s `PROFILE_REFRESH_TOKEN` secret. Save this workflow in each participating repository. Change `main` to that repository’s default branch if needed.

```yaml
name: Refresh Aryan’s profile on push
on:
  push:
    branches: [main]
permissions: {}
jobs:
  refresh:
    runs-on: ubuntu-latest
    steps:
      - name: Request a profile refresh
        env:
          GH_TOKEN: ${{ secrets.PROFILE_REFRESH_TOKEN }}
        run: gh workflow run refresh-activity.yml --repo aryanigma/aryanigma --ref main
```

The schedule also picks up eligible changes from unconnected repositories once GitHub attributes them. See [GitHub’s contribution rules](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference) and [workflow dispatch permissions](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event).

## Rebuild the illustrated assets

Run `python scripts/generate_art.py --bathory PATH_TO_BATHORY_OTF --caudex PATH_TO_CAUDEX_TTF` with FontTools installed. The two font files are build inputs. The resulting artwork contains glyph outlines.
