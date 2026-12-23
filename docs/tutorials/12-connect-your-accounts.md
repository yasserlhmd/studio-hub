# Tutorial 12: connect your accounts (the hard parts, step by step)

![The setup card and what each connection needs](../images/tut-12.jpg)

You don't need any of this to start: Content Studio designs, writes and reminds you with nothing connected. Connecting lets Claude post for you and read your results.

Say **"check my setup"**. Claude looks at what you already have and shows only what's missing for the channels you use. Below is what to expect for the parts people find hard.

## 1. Add a connector (once)

1. Tap the connector card Claude shows. If no card appears: claude.ai, then Settings, then Connectors, then Browse. Search for Composio and Connect. A free Composio account is enough to start.
2. Say **"connect Instagram"** (or Facebook, LinkedIn, YouTube). Claude sends a sign-in link.
3. Sign in and **leave every box ticked** on the permissions screen. Unticking one is the most common reason posting fails later.
4. Claude checks and tells you which account it found.

## 2. Instagram must be a professional account

Instagram only lets apps post for professional accounts, Creator or Business. It's free, and you keep your posts and followers.

1. Instagram app: your profile, then the menu (three lines), then **Settings and activity**.
2. **Account type and tools**, then **Switch to professional account**.
3. Pick a category. Choose **Creator** for a person, **Business** for a shop or brand. Business is needed if you want Claude to post Stories for you.
4. Some sign-in methods also ask for a **Facebook Page** linked to the Instagram account. Claude tells you if yours does.

Stories with stickers (polls, links) always stay in your post pack. Instagram doesn't allow apps to add stickers.

## 3. Facebook

Claude can post to a Facebook **Page** you manage, not to a personal profile. On the permissions screen, tick the Pages you want.

## 4. LinkedIn and YouTube

- **LinkedIn:** your personal profile works straight away. For a company page you need to be a page admin.
- **YouTube:** you need a channel. Verify your account once at youtube.com/verify to unlock custom thumbnails and long videos.

## 5. X: posting costs money

Posting through X's API is charged per post. Content Studio keeps X on the post pack (video, image and caption ready to post yourself) unless you choose a paid option knowing the price, or link X in Buffer's free plan (next step).

## Buffer: the short way for TikTok, X and Pinterest

Buffer's free plan holds 3 channels with 10 waiting posts each. It publishes TikTok videos publicly, so you don't make a developer app.

1. Make a free account on **buffer.com** and connect TikTok, X or Pinterest there.
2. In Claude in a browser or the desktop app, open **Plugins**, search **Buffer**, tap **Add**, then **Connect**, and approve.
3. Start a new chat and say "check my setup". Claude shows the channels it found and links each to a profile.
4. Post one approved piece first and check it is live.

Nothing goes to Buffer before you approve the final version. If Buffer refuses files, open Claude's **Settings**, then **Capabilities**, and allow `uploads.buffer.com`.

This route is new in 0.58 and hasn't been tried on a real account yet.

## 6. TikTok drafts (optional, about 30 minutes)

Choose this instead of Buffer if you want to add a sound inside TikTok before posting.

TikTok has no one-tap sign-in on the connector, so you make a small free TikTok developer app once. Claude then sends each approved video to your TikTok inbox as a draft; you add a sound and tap Post. Until you do this, you get a post pack.

1. On **developers.tiktok.com**, log in with the TikTok account you post from. **Manage apps**, then **Create app**, type **Other** (it can't be changed later).
2. Switch to the **Sandbox** tab and create a sandbox. Do every step below inside the sandbox. Production needs TikTok's review and verified websites.
3. **App details:** a 1024 x 1024 icon, a category, one line of description, terms and privacy links (Content Studio's own pages work: `github.com/yasserlhmd/studio-hub/blob/main/docs/terms.md` and `.../privacy.md`), platform **Web**, and a website link.
4. **Add products:** **Login Kit** and **Content Posting API**.
5. **Login Kit, Web, Redirect URI:** copy it from the connector's TikTok setup form (it starts with `https://backend.composio.dev/`). Exact match, no slash at the end.
6. **Scopes:** `user.info.basic`, `user.info.profile`, `user.info.stats`, `video.list`, `video.upload`, `video.publish`.
7. **Target users:** add your TikTok username. Tap **Apply changes**.
8. In the connector's TikTok setup form, paste the **sandbox** client key and secret (not the Production ones), then **Continue** and **Authorize**.

**If TikTok shows "Something went wrong",** the page names the field to fix:

| It names | Fix |
|---|---|
| client_key | You used the Production key, or added a space. Copy the Sandbox key again. |
| redirect_uri | The address isn't saved in the Sandbox's Login Kit, or differs by one character. |
| scope | A scope from step 6 is missing in the Sandbox. |

**Direct Post** can stay off. TikTok only lets unreviewed apps post as "Only me", so the inbox draft is the better route.

## 7. Threads (optional, about 25 minutes)

Threads also needs your own free Meta app, once.

1. On **developers.facebook.com**, choose **Continue with Facebook** using the account linked to your Instagram, and register as a developer.
2. **My Apps**, then **Create App**. Tick **only** "Access the Threads API". Choose "I don't want to connect a business portfolio yet".
3. **Use cases, Customize, Permissions:** add every Threads permission. In development mode they need no review, and a missing one breaks the sign-in.
4. **Settings, Redirect Callback URLs:** paste the address from the connector's Threads setup form, then press **Enter** so it becomes a tag. Put the same address in the Uninstall and Delete boxes. **Save**.
5. **App roles, Roles, add person:** choose **Threads Tester** and type your Threads username. In the Threads app, accept it: Settings, Account, Website permissions, Invites.
6. Copy the **Threads app ID** and **Threads app secret** into the connector's Threads form. On a phone the secret box can be tiny: try **App settings, Basic**, or zoom the page out. Never tap **Reset**.
7. **Continue**, then **Allow**. If the Threads login keeps looping, log in at threads.net in the same browser first (Continue with Instagram), then try again.

## 7b. Telegram channel (free, about 5 minutes)

1. Create a channel (pencil icon, New Channel), make it **Public** and give it a link name.
2. Open **@BotFather** (blue tick), tap **Start**, send `/newbot`, give a name and a username ending in `bot`. Check the exact username in BotFather's "Done!" message.
3. In BotFather tap your bot, then **API Token**, and copy the code into your notes. Never paste it into the chat.
4. In your channel: Edit, Administrators, Add Admin, type the bot's username, keep **Manage Messages** on (it includes posting), switch the rest off, Save.
5. Ask Claude to connect Telegram and paste the token only into the secure connect form.

## 7c. Ad managers (optional)

- **Meta, TikTok, Google Ads:** one connect link each. For Meta choose "current Businesses only"; for Google enter the 10-digit Customer ID of an account that is not cancelled.
- **Snapchat Ads:** finish the Ads Manager signup (choose Skip Ad Creation), add a business address, then Business Details, OAuth Apps, + OAuth App with the redirect `https://backend.composio.dev/api/v1/auth-apps/add`; add its keys in the Composio dashboard, then connect. Check the ad account time zone.
- **LinkedIn and X Ads:** create a developer app and apply for ads API access; connection waits for their approval.

## 8. Free AI inside Claude (Hugging Face)

Free AI pictures, character pictures, voice change, talking photos and lip sync, on your own free daily allowance (a few GPU minutes).

1. Make a free account on huggingface.co.
2. In claude.ai (a phone browser works): **Plugins**, then **Add**, then **Custom connector**. Address: `https://huggingface.co/mcp?login`. Sign in and **Authorize**.
3. On **huggingface.co/settings/mcp**, add the Spaces Claude lists for you.
4. If you also have the Hugging Face connector from Claude's gallery, remove it. It has Spaces switched off and can't be changed.
5. Start a **new chat** and say **"make a test image"**.

## 9. Free keys from your phone (Groq and Kaggle)

Keys go only into the connector's secure form, never into the chat.

- **Groq** (large-model captions, free): console.groq.com, then **API Keys**, then **Create**. Say "connect Groq" and paste the key into the form.
- **Kaggle** (free GPU, about 30 hours a week): verify your phone in kaggle.com Settings first. Then **API Tokens**, then **Generate**, and copy the new token (it starts with `KGAT_`) with its copy icon. Say "connect Kaggle" and paste it into the form's single field.

If a key ever ends up in a chat or a screenshot, delete it on the provider's site and make a new one.

## 10. Captions, clipper and voice models offline

Only needed for the offline models in Claude's workspace. Groq captions and the Hugging Face connector don't need it.

- **Paid individual plan:** claude.ai in a web browser, then Settings, then Capabilities. Add `huggingface.co` to allowed domains.
- **Team or Enterprise:** ask your admin to add it.

## Good to know

- Claude never asks for passwords or keys in the chat.
- Connector sign-in links expire after about 10 minutes. If one has expired, ask for a new one.
- After adding a connector, start a new chat so Claude can see its tools.
- A developer app used only by you stays in testing (sandbox or development) mode. That is enough for your own account, with no review.
- Each profile posts only from its own account. A client's account is never mixed with yours.
- If a connection expires, Claude shows the reconnect card once and keeps your post pack ready meanwhile.

## Get every new version automatically

When you say "check my setup", Claude also checks how Content Studio was installed. If you uploaded a `.plugin` file, you won't get updates by yourself, so Claude offers this once:

1. In claude.ai (a phone browser works), open **Customize**, then **Plugins**.
2. Uninstall the uploaded Content Studio. Your Studio Hub and data are kept.
3. **+**, then **Add marketplace**, then `yasserlhmd/studio-hub`, then **Install**.
4. Turn on **Sync automatically** for that marketplace.

If you already installed from the marketplace, Claude only reminds you to check that the sync switch is on.

**Staying on the latest version:** open chats switch to a new release by themselves (live updates), so you keep working in your project's chat. New chats get it after the marketplace syncs; **Check for updates** (Customize, Plugins) makes that faster.
