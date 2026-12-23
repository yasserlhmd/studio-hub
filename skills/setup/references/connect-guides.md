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

## 6. TikTok, X and Threads: what to expect

- TikTok: apps that TikTok has not audited can only direct-post privately, so Content Studio sends the video to the TikTok inbox as a draft instead (upload with publish off, the AI label set when it applies). TikTok notifies the user; they open it, paste the caption from the post pack and post it publicly. One tap instead of a private post.
- Easier for TikTok: Buffer's free plan publishes publicly with no developer app (guide 13). The setup below is for users who want drafts in the TikTok inbox, for example to add a trending sound.
- TikTok setup (tested from a phone, about 30 minutes): on Composio, TikTok has no ready sign-in, so the user makes a free TikTok developer app. Do everything in the **Sandbox** (Production needs verified URLs and TikTok review):
  1. developers.tiktok.com > Manage apps > Create app, type **Other** (cannot be changed later).
  2. Sandbox tab > Create sandbox. In the sandbox: App details (1024 px icon, category, description, terms and privacy links such as the repo's `docs/terms.md` and `docs/privacy.md`, platform Web, Web URL).
  3. Sandbox > Add products: **Login Kit** and **Content Posting API**. Login Kit > Web > Redirect URI: the one shown on the Composio form (currently `https://backend.composio.dev/api/v1/auth-apps/add`, no trailing slash). Direct Post optional (unreviewed apps can only post as "Only me").
  4. Sandbox > Scopes: `user.info.basic`, `user.info.profile`, `user.info.stats`, `video.list`, `video.upload`, `video.publish` (Composio asks for all of them; a missing one gives a "scope" error).
  5. Sandbox settings > Target users: add the user's TikTok account. Apply changes.
  6. dashboard.composio.dev > TikTok > Connect account: paste the **sandbox** client key and secret (not the Production ones), Continue, Authorize.
  TikTok's error page names the wrong field (client_key, redirect_uri or scope). Until this is done, the post pack is the default.
- X: posting through the API costs money per post (about $0.015, or $0.20 with a link). Content Studio keeps X on the post pack unless the user turns automatic posting on for X knowing the price, or links X in Buffer's free plan (guide 13).
- Threads setup (tested from a phone, about 25 minutes): Composio needs the user's own Meta app.
  1. developers.facebook.com > Continue with Facebook (the account linked to Instagram) > register as a developer.
  2. My Apps > Create App > use case **Access the Threads API** only > "I don't want to connect a business portfolio yet".
  3. Use cases > Customize > Permissions: add every Threads permission (development mode needs no review; a missing one breaks Composio's login).
  4. Settings: Redirect Callback URLs `https://backend.composio.dev/api/v1/auth-apps/add`, press Enter so it becomes a chip, same address in Uninstall and Delete, Save.
  5. App roles > Roles > add person > **Threads Tester** > the user's Threads username; accept in the Threads app (Settings > Account > Website permissions > Invites).
  6. Copy the Threads app ID and secret (if the secret box is too small on a phone: App settings > Basic, or Chrome zoom 50 percent; never Reset) into dashboard.composio.dev > Threads > Connect account.
  7. If the Threads login loops: log in at threads.net in the same browser first (Continue with Instagram), allow third-party cookies, then connect again.
  Limit: 250 posts a day. Until this is done: post pack.
- Offer these setups only when the user asks for automatic posting on that channel; the post pack is a complete free route.

## 7. Free AI inside Claude: the Hugging Face connector

Why: free AI pictures, character pictures, voice change, talking photos and lip sync, on the user's own free Hugging Face allowance (about 5 GPU minutes a day). Works from a phone. The connector in Claude's gallery has Spaces switched off (its address ends in `gradio=none`) and cannot be edited, so add a custom connector instead.
1. Make a free account on huggingface.co if there is none.
2. Open claude.ai in a browser (on a phone, turn on the desktop-site view if the menu is cut off) > Plugins (or Settings > Connectors) > **Add** > **Custom connector**.
3. Server URL: `https://huggingface.co/mcp?login` (nothing after "login"). Name: "Hugging Face Spaces". Keep OAuth and automatic registration. Tap **Add**.
4. Sign in to Hugging Face. On the permissions screen keep "Do not grant access to any of your organizations" and tap **Authorize**.
5. On huggingface.co/settings/mcp, under Spaces tools, add the Spaces that `install/check_spaces.py` lists as ok (character pictures, new angles, voice change, Arabic narrator, talking photo, lip sync, short video, quick images). Remove any Space the page says is no longer available as MCP.
6. If the gallery Hugging Face connector is also added, remove it (its tools would be doubled).
7. Start a new chat and say "make a test image". Claude checks it works.

If it doesn't work: "gradio=none is set" (the gallery connector is still the one in use: step 2 to 6); "Not Found" from one Space (that Space's MCP endpoint is broken; Claude uses the next route); "quota exceeded" (the free daily GPU time is used up; it resets 24 hours after first use).

## 8. Let Claude's workspace download models (allowed domains)

Why: only the local models (offline Whisper captions, the clipper, the offline narrator voice) download from huggingface.co, which Claude's workspace blocks by default. Groq captions (guide 9) and the Hugging Face connector (guide 7) do not need this.
1. On a paid individual plan: claude.ai in a web browser > Settings > Capabilities > allowed domains: add `huggingface.co` (and `cdn-lfs.huggingface.co`, `cas-bridge.xethub.hf.co` if downloads still fail).
2. On a Team or Enterprise plan: ask the organization's admin to add them (Organization settings > Capabilities).

## 9. Free keys, entered in a connector's form (phone) or on a computer

Keys never go in the chat. On a phone, add the matching app to the connector platform (guide 1): Claude sends a link, the user pastes the key into that secure form. On a computer, the same key can be set as an environment variable for the scripts instead.

| Key | What it unlocks | Get it | Phone (connector app) | Computer (environment variable) |
|---|---|---|---|---|
| Groq | Large Whisper captions, 8 hours of audio a day, free, no card | console.groq.com > API Keys > Create | groqcloud | `GROQ_API_KEY` |
| Kaggle | Free GPU about 30 hours a week (voice clone, lip sync, pictures, batches) | Verify your phone in kaggle.com > Settings first, then Settings > API Tokens > Generate and copy the `KGAT_` token with its copy icon. The connector form has one field: paste the new token there (tested; a legacy key failed) | kaggle | `KAGGLE_API_TOKEN` and `KAGGLE_USERNAME` (legacy: `KAGGLE_KEY`) |
| Hugging Face token | Script route to Spaces the connector cannot reach (Chatterbox, Lahgtna Gulf voice) | huggingface.co > Settings > Access Tokens > New token (Read) | not needed with guide 7, except for those Spaces | `HF_TOKEN` |
| Cloudflare | About 150 extra AI images a day | dash.cloudflare.com > AI > Workers AI > Use REST API (Account ID and a token with Workers AI permission) | not available | `CF_ACCOUNT_ID`, `CF_API_TOKEN` |

If a key was pasted into a chat by mistake: delete it on the provider's site, create a new one, and enter the new one in the form.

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
- The version stays old although Sync automatically is on (a known problem on some personal accounts): marketplace menu > **Check for updates**. Still old: remove the marketplace, add it again (steps 3 and 4), then start a new chat. The Studio Hub data stays.
- "Cannot access repository": check the spelling; the repository must be public (it is).
- Two copies listed: remove the uploaded one; keep the marketplace one.
- Claude Code: `/plugin marketplace add yasserlhmd/studio-hub`, then `/plugin install content-studio@content-studio`.

## 13. Buffer: TikTok, X and Pinterest without a developer app

Why: Buffer's free plan (3 channels, 10 waiting posts each) can publish TikTok videos publicly, and covers X and Pinterest. Not needed for a channel that already posts another way.
1. The user makes a free account at **buffer.com** and connects the channel there (Channels > connect, sign in to TikTok, X or Pinterest, approve). Up to 3. Signing up and approving are theirs to do.
2. In Claude in a browser or the desktop app: **Plugins**, search **Buffer**, **Add**, then **Connect**, sign in to Buffer and approve. Show the connector card instead when it is available. Add it from the directory, not by address: only that version takes files from the chat.
3. Start a new chat and say "check my setup". Claude lists the Buffer channels and links each to a profile.
4. First post: something the user has approved, on one channel. Check it is live before using Buffer for the rest.

If it doesn't work:
- Files don't reach Buffer: Settings > **Capabilities** > allow file transfers, and add `uploads.buffer.com` to the allowed domains. On Team or Enterprise an owner does this.
- The connector was added before December 9, 2026: disconnect and connect again, so it can take files.
- "Requires notification scheduling": the Instagram account is personal (guide 2).
- A channel says disconnected: reconnect it inside Buffer.
