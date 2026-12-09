# Chronicle setup

The README's **Chronicle** counts every commit you authored on **every branch** of **every repository** your account can reach: your own, ones you collaborate on, and organisation repos like TrinityByteORG. Commits are deduplicated by SHA, so forks and merged branches don't double count. Only totals and dates are published. Repository names, messages and SHAs never leave the script.

GitHub's own green graph counts far fewer: only default-branch commits, in repos where GitHub credits you.

## One-time setup

1. Signed in as `aryanigma`, create a [classic token with `repo` and `read:org`](https://github.com/settings/tokens/new?scopes=repo,read:org&description=Profile%20chronicle). If an organisation uses SSO, click **Configure SSO → Authorize** next to the token.
2. Save it as `PROFILE_ACTIVITY_TOKEN` in [this repo's Actions secrets](https://github.com/aryanigma/aryanigma/settings/secrets/actions).
3. Run **Refresh the chronicle** from the [Actions tab](https://github.com/aryanigma/aryanigma/actions). After that it refreshes every hour and on every push to `main`, and publishes to the `profile-data` branch.

## Rebuild locally

```
pip install fonttools
python scripts/build_profile.py                                   # hero
PROFILE_ACTIVITY_TOKEN=$(gh auth token) python scripts/generate_activity.py   # chronicle
python scripts/test_activity.py
```

Titles are set in Caudex Bold (SIL Open Font License, `scripts/fonts/OFL.txt`) and converted to outlines, so they look the same on every device.
