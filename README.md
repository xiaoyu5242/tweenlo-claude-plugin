# Tweenlo plugin

Turn an article into a narrated explainer animation in one conversation with Claude. The result is saved to your [Tweenlo](https://tweenlo.com) account, where you add voice-over, preview it and export a video.

Claude writes the script and JavaScript drawing code for each shot. The plugin does not use image, video or audio generation models.

## Setup
1. Add the plugin from the plugin directory.
2. Open the plugin's Connectors tab, connect, and sign in to your Tweenlo account.
3. Claude asks for your approval when it first uses each Tweenlo tool. It reads a project with get_project and get_module, and changes it with save_script, edit_script, save_module, update_module and save_shot. Approve them as the prompts appear.

## Usage
Click “Copy prompt” on an episode page of the website, or write for example:
- Use tweenlo to make the full animation for project ep_xxx
- Use tweenlo to redo shot map of project ep_xxx
- Use tweenlo to edit shot map of project ep_xxx: make the arrow move more slowly
- Use tweenlo to edit shared module mod_xxx (preview it in project ep_xxx): make the whale a darker color

## Your data
- **Saved to your Tweenlo account:** your article, the script and subtitles, the art style, the animation code, and the names of data packages it uses (such as world maps). Don't submit content you don't want stored there.
- **Never sent by the plugin:** audio. Voice-over is added on the website.
- Claude may search the web for visual reference, using only the names of objects, not your article text.
- Your project is read or changed only when you ask Claude to work on it.

## Good to know
- The plugin contains instructions and a connector address only, with no programs. If Claude can't render the visuals itself, check them in the preview on the website and ask Claude to fix what you see.
- Line durations and pronunciation aren't checked until you add voice-over on the website.

## Privacy, support and license
- [Privacy policy](https://tweenlo.com/privacy) · [Terms of service](https://tweenlo.com/terms) · [Report an issue](https://github.com/xiaoyu5242/tweenlo-claude-plugin/issues)
- Proprietary software, © CYBERBARD LTD. You may only use and run it unmodified, for use with Tweenlo. See [LICENSE](LICENSE).
- This repository is generated on each release, so pull requests can't be merged here.
