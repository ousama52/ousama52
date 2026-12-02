# Review, test, and publish The Nexus Archive

## Local preview

Run this from the repository root:

```sh
python3 -m http.server 8765
```

Open [the profile Overview preview](http://localhost:8765/preview/) and [the playable game](http://localhost:8765/docs/). The preview renders the README with a sample sidebar and pinned repositories. Its launch graphic opens the local game. The real README points to [the GitHub Pages game](https://ousama52.github.io/ousama52/).

## Verify the implementation

Use Python 3.10+ and Node.js 22+.

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
node --test tests/mission.test.mjs
actionlint .github/workflows/update-profile.yml
```

- Start a mission. Move with **A/D** or **←/→**, hold **Space** to fire, use **Shift** when enemies approach the Core, and use **Esc** to pause or resume.
- On a phone, drag across the field or hold a direction button to move. Hold **Fire**, tap **Firewall**, and use **Pause** at the top. Scroll outside the field to see telemetry.
- Play through a completed mission, then reload to check the saved personal best. The game uses local storage for completed runs and achievements. Sound starts off each time the page loads.
- Open the profile preview at desktop and phone widths. Expand the mission descriptions and select the launch graphic.

## Activate the GitHub profile and Pages after review

1. Use `ousama52/ousama52` as a public repository. Review this commit before publishing it as the default branch. As the remote was empty when checked, the first push can establish the repository’s default branch. If it remains empty, the reviewed local commit can be pinned to `main` by running `git push -u origin HEAD:main`. If another initial commit exists by then, integrate on a review branch using the repository’s normal process.
2. Check that [your profile Overview](https://github.com/ousama52) renders the root `README.md`. Use **Share to profile** if GitHub shows it.
3. In [repository Pages settings](https://github.com/ousama52/ousama52/settings/pages), choose **Deploy from a branch**, select the reviewed default branch and **/docs**, then save.
4. Once Pages reports a successful deployment, open [Defense Protocol](https://ousama52.github.io/ousama52/) and check both the README’s launch graphic and the game’s return link.

## Activate the activity updater

1. Enable GitHub Actions in the repository if necessary. The workflow requests `contents: write` so its built-in token can update the two generated assets. Branch rules must allow that workflow to commit. If the repository requires pull requests for generated changes, adapt the commit step to the repository’s review policy.
2. Open [repository Actions](https://github.com/ousama52/ousama52/actions), select **Update public profile statistics**, and choose **Run workflow** on the default branch.
3. The schedule is 03:43 UTC daily (12:43 JST). GitHub can delay scheduled runs. It may disable a public repository’s scheduled workflows after 60 days without repository activity.
4. A REST failure leaves valid assets in place and reports the failed run. Check the Actions log and run the workflow again after service recovers. The updater emits public-only counts and never writes the token into rendered files.

The Contribution Matrix counts selected events for owned public repositories in the last 84 UTC days, subject to the API feed’s retention and pagination. The public GitHub profile links to the native contribution calendar for its independently calculated totals. Mission descriptions and per-repository star counts in the README represent the dated snapshot described there.

## Regenerate artwork and preview

GitHub Pages and the shipped preview need no build step. To update the source artwork, install `fonttools` and obtain the OFL Cinzel and Cormorant Garamond variable TTFs from the [Google Fonts source repository](https://github.com/google/fonts/tree/main/ofl). Save them outside this repository as `cinzel.ttf` and `cormorantgaramond.ttf` in the same directory. The included font licenses cover the font files and typography sources.

```sh
python3 -m pip install fonttools 'Markdown==3.10'
python3 scripts/generate-assets.py --font-dir /path/to/fonts
python3 scripts/build-preview.py
python3 scripts/update-github-stats.py
```

The statistics script works anonymously at GitHub’s public rate limit. It also supports an optional `GH_TOKEN` environment variable.
