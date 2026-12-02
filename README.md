# tweenlo plugin

Lets Claude turn an article into an explainer animation in a single conversation and save it to the Tweenlo website (script, shared modules and the code of each shot).

## Installation
1. Install the plugin in Claude: from the plugin directory, or go to Customize → Plugins → Add → Upload plugin and upload a zip of this repository.
2. Open the plugin's Connectors tab, connect once and sign in to your [Tweenlo](https://tweenlo.com) account.
3. Turn on code execution (the skill renders in a sandbox to check its own work).

## Usage
Click “Copy prompt” on an episode page of the website to get a prompt, for example:
- Use tweenlo to make the full animation for project ep_xxx
- Use tweenlo to redo shot map of project ep_xxx
- Use tweenlo to edit shot map of project ep_xxx: make the arrow move more slowly
- Use tweenlo to edit shared module mod_xxx (preview it in project ep_xxx): make the whale a darker color

## Data
**Sent to and saved on the Tweenlo website (under the account you signed in with):**
- the script (spoken text and subtitles) and the art style description;
- the JavaScript animation code of shared modules and shots (drawn live in the browser; it is not a video file);
- the name, version and file name of data packages a shot needs (such as map data), not the file contents;
- the project IDs and change requests you give in the conversation.

**Not sent:**
- Any audio. The plugin doesn't record or process speech and has no way to upload audio. You add voice-over separately on the website (system speech, recording or imported audio), which is a feature of the website itself.
- Screenshots and contact sheets produced by the render check. They are only viewed in the code execution sandbox on your side; the plugin can't upload images.

**Also:**
- Claude may search the web for reference material (search terms contain only the names of objects, not your article text). Reference material is not saved to the website.
- You need a Tweenlo website account and must authorize it on the Connectors tab.
- Project data is only read or written when you ask Claude to make or change an animation.
- Your article is saved on the website along with the script, so don't submit content you don't want stored there.

## Notes
- `skills/make-animation/scripts/runner.js` is the same animation runner the website uses, so what the render check draws matches the website.
- No speech model is included: line durations are estimated and pronunciation isn't checked. Real voice-over is done on the website with system speech, recording or imported audio.

## Privacy, support and license
- [Privacy policy](https://tweenlo.com/privacy) · [Terms of service](https://tweenlo.com/terms)
- Questions and bug reports: [GitHub issues](https://github.com/xiaoyu5242/tweenlo-claude-plugin/issues)
- Proprietary software, © CYBERBARD LTD, all rights reserved: you may only install and run it unmodified, for use with Tweenlo. See [LICENSE](LICENSE). Bundled third-party software is listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- This repository is generated from a private source repository on each release, so pull requests can't be merged here. Please open an issue instead.
