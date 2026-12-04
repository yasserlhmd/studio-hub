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

## 5. TikTok and X: honest limits

- **TikTok:** posts made through apps that TikTok hasn't audited come out private. Claude checks the first one. If it's private, TikTok stays on the post pack, and you can make that post public in the app.
- **X:** posting through X's API costs money per post. Content Studio keeps X on the post pack unless you turn it on knowing the price.

## 6. Free AI images inside Claude

1. Add the **Hugging Face** connector and sign in with a free account.
2. On huggingface.co: **Settings, then MCP**, and turn on **Spaces**.
3. Say **"make a test image"**.

## 7. Captions, clipper and voice models

These download free models from huggingface.co, which Claude's workspace blocks by default.

- **Paid individual plan:** claude.ai in a web browser, then Settings, then Capabilities. Add `huggingface.co` to allowed domains.
- **Team or Enterprise:** ask your admin to add it.
- **Free plan:** run the tools on your computer (see the [installation guide](../installation.md), Level 2).

## Good to know

- Claude never asks for passwords or keys in the chat.
- Each profile posts only from its own account. A client's account is never mixed with yours.
- If a connection expires, Claude shows the reconnect card once and keeps your post pack ready meanwhile.

## Get every new version automatically

When you say "check my setup", Claude also checks how Content Studio was installed. If you uploaded a `.plugin` file, you won't get updates by yourself, so Claude offers this once:

1. In claude.ai (a phone browser works), open **Customize**, then **Plugins**.
2. Uninstall the uploaded Content Studio. Your Studio Hub and data are kept.
3. **+**, then **Add marketplace**, then `yasserlhmd/studio-hub`, then **Install**.
4. Turn on **Sync automatically** for that marketplace.

If you already installed from the marketplace, Claude only reminds you to check that the sync switch is on.
