# Hoard setup

The README's **Hoard** counts every commit you authored on **every branch** of **every repository** your account can reach: your own, ones you collaborate on, and organisation repos. Commits are deduplicated by SHA, so forks and merged branches don't double count. Only totals and dates are published. Repository names, messages and SHAs never leave the script.

GitHub's own green graph counts far fewer: only default-branch commits, in repos where GitHub credits you.

## One-time setup

1. Signed in as `aryanigma`, create a [classic token with `repo` and `read:org`](https://github.com/settings/tokens/new?scopes=repo,read:org&description=Profile%20hoard). If an organisation uses SSO, click **Configure SSO → Authorize** next to the token.
2. Save it as `PROFILE_ACTIVITY_TOKEN` in [this repo's Actions secrets](https://github.com/aryanigma/aryanigma/settings/secrets/actions).
3. Run **Refresh the hoard** from the [Actions tab](https://github.com/aryanigma/aryanigma/actions). After that it refreshes every six hours and on every push to `main`, redraws every picture that shows your numbers, and commits them to `main` only when something changed.

## Commits made under another name

A commit counts as yours if GitHub links it to `aryanigma`, **or** its author name is one of `MY_NAMES` in `scripts/generate_activity.py` (Aryan Ali Khan, aryanigma, aryan-minhas), **or** it matches a claim.

For repos where you committed through a shared account (a team account several people commit through), add a secret named `PROFILE_CLAIMS` with one `owner/repo email` per line:

```
your-org/some-repo team@your-company.com
```

If teammates also used that account in the same repo, add an author name after the email (`owner/repo email Author Name`) to count only the commits signed with it.

Claims are per repo, so teammates' work under the same shared account elsewhere isn't counted. They live in a secret so private repo names stay out of this public repo.

## It never counts itself

Commits to this profile repo are never counted, by you or by the refresh job, so refreshing can't inflate the number.

## Refresh by hand

```
pip install fonttools pillow
.\scripts\refresh.ps1
```

Put your claims, in the same format as the secret, in a `.claims` file at the root. Never commit it: it names private repos.

Text is set in Fraunces (SIL Open Font License, `scripts/fonts/OFL.txt`) and converted to outlines, so they look the same on every device.
