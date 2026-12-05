# Guides for the hard parts

Give one numbered step at a time and wait for "done". Use the user's language; button names stay as the app shows them in English if the user's app is in English. Menus move between app versions: if a name is not found, ask the user what they see and adapt.

## 1. Add a connector platform (for posting and results)

Why: Claude needs a connector to post and read results for the user. Composio is one free-to-start option that covers Instagram, Facebook, LinkedIn, YouTube, TikTok and X.
1. Show the connector card from the registry search (one tap). If the card cannot show, tell the user: claude.ai > Settings > Connectors > Browse > search "Composio" > Connect, then sign in or create a free Composio account.
2. Back in the chat, ask Claude to connect a channel ("connect Instagram"). Claude gets a sign-in link from the connector and sends it.
3. The user opens the link, signs in to the social account, and approves the permissions screen. All boxes on that screen should stay ticked, or posting will fail.
4. Claude checks the connection and reads the account name.

If it doesn't work: the sign-in window closed early (open the link again); a box was unticked on the permissions screen (reconnect and leave all ticked); the connector says the account type is wrong (see guide 2).

## 2. Make Instagram a professional account

Why: Instagram only allows posting and insights through apps for professional accounts (Creator or Business). Personal accounts cannot be connected.
1. In the Instagram app: profile > the menu (three lines) > Settings and activity.
2. Find "Account type and tools" (on some versions: Account > Switch account type).
3. Tap "Switch to professional account". Choose a category.
4. Choose **Creator** for a person, **Business** for a shop, brand or organization. Business is needed if Claude should post Stories for you.
5. Skip the optional steps, or fill them later. Nothing is lost: posts and followers stay.

If the connector asks for a Facebook Page (some sign-in methods do): see guide 3, then link the Page in Instagram: Settings > Account type and tools (or Accounts Center) > Sharing to other apps / Connected experiences > Facebook > choose the Page.

If it doesn't work: the account is still personal (check step 3 again); the Facebook Page is linked to a different Instagram account; the Page needs "Page Publishing Authorization" (Facebook shows a notice on the Page; follow it, it is an identity check).

## 3. Facebook Page (needed to post on Facebook, and for some Instagram connections)

1. The user must be an admin (full control) of the Page: on Facebook, open the Page > Settings > Page access (or New Pages experience > Page roles).
2. No Page yet: Facebook menu > Pages > Create new Page; a name and category are enough.
3. When connecting through the connector, the permissions screen lists Pages and Instagram accounts: tick the ones Claude should use.

If it doesn't work: the Page was not ticked on the permissions screen (reconnect and tick it); the user only has a partial role on the Page.

## 4. LinkedIn

1. Personal profile: connect with the connector; nothing else is needed.
2. Company page: the user must be a page admin (LinkedIn page > Admin tools > Manage admins). Then connect again and choose the page.

## 5. YouTube

1. The Google account needs a YouTube channel (youtube.com > profile picture > Create a channel).
2. For custom thumbnails and long videos, verify the account once: youtube.com/verify (a phone code).
3. Connect through the connector and pick the channel.

## 6. TikTok and X: what to expect

- TikTok: apps that TikTok has not audited can only direct-post privately, so Content Studio sends the video to the TikTok inbox as a draft instead (upload with publish off, the AI label set when it applies). TikTok notifies the user; they open it, paste the caption from the post pack and post it publicly. One tap instead of a private post.
- X: posting through the API costs money per post (about $0.015, or $0.20 with a link). Content Studio keeps X on the post pack unless the user turns automatic posting on for X knowing the price.

## 7. Free AI images and video inside Claude (Hugging Face)

1. Add the Hugging Face connector (card from the registry, or claude.ai > Settings > Connectors > Hugging Face) and sign in with a free Hugging Face account.
2. Turn on Spaces for the connector: on huggingface.co, open Settings > MCP, and turn on the Spaces tools (add `evalstate/flux1_schnell`, `mcp-tools/Qwen-Image-Fast` and `zerogpu-aoti/wan2-2-fp8da-aoti-faster` if the page asks which Spaces to add).
3. Back in Claude: "make a test image". Claude checks it works.

If it doesn't work: the connector says invoke is disabled (step 2 not saved yet); "quota exceeded" (the free daily GPU time is used up; it resets 24 hours after first use).

## 8. Let Claude's workspace download models (allowed domains)

Why: captions from speech, the clipper and the free voice download their models from huggingface.co, which Claude's workspace blocks by default.
1. On a paid individual plan: claude.ai in a web browser > Settings > Capabilities > allowed domains: add `huggingface.co` (and `cdn-lfs.huggingface.co`, `cas-bridge.xethub.hf.co` if downloads still fail).
2. On a Team or Enterprise plan: ask the organization's admin to add them (Organization settings > Capabilities).
3. On the Free plan this is not available: use the computer route (guide 10) or attach videos and let Claude caption from the script.

## 9. More free AI images per day (optional)

- Cloudflare (about 150 images a day free): create a free account at dash.cloudflare.com > AI > Workers AI > "Use REST API": copy the Account ID, create an API token with Workers AI permission. On the computer that runs the tools, set `CF_ACCOUNT_ID` and `CF_API_TOKEN` as environment variables. Never paste the token into the chat.
- Hugging Face Spaces from Claude: the Hugging Face connector from Claude's gallery runs with Spaces switched off (its address ends in gradio=none), so Spaces can be listed but not run. Fix, from a phone browser or a computer: open claude.ai in the browser > Settings > Connectors > Add custom connector, name it "Hugging Face Spaces", URL `https://huggingface.co/mcp?login`, add, sign in to Hugging Face and allow. Then turn off or disconnect the gallery Hugging Face connector so the tools are not doubled. Start a new chat to load the tools.
- Hugging Face Spaces in the connector (free, works from a phone): huggingface.co/settings/mcp > Spaces tools, add the Spaces that `install/check_spaces.py` lists as ok (voice clone, Arabic dialect voice, voice change, lip sync, character pictures, short video). Remove any Space the page says is no longer available as MCP. Spaces change, so the plugin checks them before each release.
- Hugging Face token (your own free GPU allowance): huggingface.co > Settings > Access Tokens > New token (read). Set `HF_TOKEN` on the computer. A free account gets 5 GPU minutes a day (and a few runs); without it, calls share 2 minutes. PRO is not required.
- Better Arabic captions (free): console.groq.com > API Keys > Create. Set `GROQ_API_KEY` on the computer. The captions tool then uses the large Whisper model (8 hours of audio a day free, no card).
- Free GPU for voice clone, voice change and large speech models: make a Kaggle account, verify your phone, then kaggle.com > Settings > API > Create New Token. Run `pip install kaggle` and set `KAGGLE_USERNAME` and `KAGGLE_KEY` on the computer. About 30 GPU hours a week, free. Check with `python3 skills/production/scripts/gpu_kaggle.py status`.

## 10. Tools on your own computer (optional, for heavy video work)

1. Install Python 3.10 or newer and FFmpeg (the installation guide lists the command for each system).
2. Download the plugin folder from the GitHub release.
3. In a terminal, in that folder: `python3 install/check.py --install --models`.
4. To let Claude use these tools and your files directly: open this chat in the Claude desktop app, + menu > Add folder, choose your content folder.

## 11. Remove a duplicate

If two copies of Content Studio (or an older content plugin with the same job) are installed: claude.ai > Settings > Plugins (or Customize) > remove the older one. Data in the Studio Hub is not affected.

## 12. Get every new version automatically (marketplace)

Use when `install.source` is `file`, or to confirm the sync switch. Works from a phone browser.
1. Open **claude.ai** in a browser (on a phone: Safari or Chrome; turn on the desktop-site view if the menu is cut off). Open **Customize**, then **Plugins**.
2. If Content Studio is listed as uploaded, remove it first: open it, then **Uninstall**. Your Studio Hub and all your data stay; they live in your artifacts, not in the plugin.
3. Tap **+**, then **Add marketplace**, and enter `yasserlhmd/studio-hub`.
4. Tap **Install** on Content Studio.
5. On the Content Studio marketplace, open its menu and turn on **Sync automatically**.
6. Start a new chat and say "check my setup". Claude confirms it now comes from the marketplace.

Team and Enterprise: an Owner can do this once for everyone in Organization settings, then **Plugins & skills**, then **Sync from GitHub**.

If it doesn't work:
- "Cannot access repository": check the spelling; the repository must be public (it is).
- Two copies listed: remove the uploaded one; keep the marketplace one.
- Claude Code: `/plugin marketplace add yasserlhmd/studio-hub`, then `/plugin install content-studio@content-studio`.

