# Tweenlo plugin

Turn an article into an animated explainer video, just by chatting with Claude. Claude writes the script and draws every scene. The result is saved to your [Tweenlo](https://tweenlo.com) account, where you add your voice, preview it and export the video.

## How to start
1. Add this plugin, open its Connectors tab, click Connect and sign in to your Tweenlo account.
2. On the Tweenlo website, create an episode and paste in your article.
3. On the episode page, click “Copy prompt”, then paste it into Claude. Claude makes the whole animation and saves it to the episode.
4. Back on the website, record your voice-over, preview it and export the video.

## More things you can ask
- Use tweenlo to make the full animation for project ep_xxx
- Use tweenlo to redo shot map of project ep_xxx
- Use tweenlo to edit shot map of project ep_xxx: make the arrow move more slowly
- Use tweenlo to edit shared module mod_xxx (preview it in project ep_xxx): make the whale a darker color

Your episode page shows the real project ID to use in place of ep_xxx.

## Your data
- **Saved to your Tweenlo account:** your article, the script and subtitles, the art style, the animation code, and the names of data packages it uses (such as world maps). Don't submit content you don't want stored there.
- **Never sent by the plugin:** audio. Voice-over is added on the website.
- Claude may search the web for visual reference, using only the names of objects, not your article text.
- Your project is read or changed only when you ask Claude to work on it.

## Good to know
- If a scene doesn't look right, check it in the preview on the website and tell Claude what to fix.
- Timing and pronunciation are only checked after you add your voice-over on the website.
- Claude writes the script and drawing code itself. The plugin does not use image, video or audio generation models.

## Privacy, support and license
- [Privacy policy](https://tweenlo.com/privacy) · [Terms of service](https://tweenlo.com/terms) · [Report an issue](https://github.com/xiaoyu5242/tweenlo-claude-plugin/issues)
- Proprietary software, © CYBERBARD LTD. You may only use and run it unmodified, for use with Tweenlo. See [LICENSE](LICENSE).
- This repository is generated on each release, so pull requests can't be merged here.
