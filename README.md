# Tweenlo plugin

Turn an article into a narrated explainer animation in one conversation with Claude. The result is saved to your [Tweenlo](https://tweenlo.com) account, where you add voice-over, preview it and export a video.

Claude writes the script and JavaScript drawing code for each shot. The plugin does not use image, video or audio generation models.

## Setup
1. Install the plugin from the plugin directory, or upload a zip of this repository under Customize → Plugins → Add → Upload plugin.
2. Open the plugin's Connectors tab, connect, and sign in to your Tweenlo account.
3. Turn on code execution, so Claude can check the visuals it draws. For this check, the plugin runs its bundled Python scripts, installs `playwright==1.65.2` (and its dependencies) with pip and downloads Chromium into the code execution environment. In Claude Code, that environment is your own computer.
4. Optional: to avoid repeated approval prompts, set the Tweenlo tools to **Always allow** under the connector's Tool permissions. Claude can then change your Tweenlo projects, including deleting shots, without asking each time.

## Usage
Click “Copy prompt” on an episode page of the website, or write for example:
- Use tweenlo to make the full animation for project ep_xxx
- Use tweenlo to redo shot map of project ep_xxx
- Use tweenlo to edit shot map of project ep_xxx: make the arrow move more slowly
- Use tweenlo to edit shared module mod_xxx (preview it in project ep_xxx): make the whale a darker color

## Your data
- **Saved to your Tweenlo account:** your article, the script and subtitles, the art style, the animation code, and the names of data packages it uses (such as world maps). Don't submit content you don't want stored there.
- **Never sent by the plugin:** audio, or the screenshots from the visual check. Voice-over is added on the website.
- Claude may search the web for visual reference, using only the names of objects, not your article text.
- Your project is read or changed only when you ask Claude to work on it.

## Good to know
- Line durations are estimated and pronunciation isn't checked until you add voice-over on the website.
- `runner.js` is the same animation runner the website uses.

## Privacy, support and license
- [Privacy policy](https://tweenlo.com/privacy) · [Terms of service](https://tweenlo.com/terms) · [Report an issue](https://github.com/xiaoyu5242/tweenlo-claude-plugin/issues)
- Proprietary software, © CYBERBARD LTD. You may only install and run it unmodified, for use with Tweenlo. See [LICENSE](LICENSE) and [third-party notices](THIRD_PARTY_NOTICES.md).
- This repository is generated on each release, so pull requests can't be merged here.
