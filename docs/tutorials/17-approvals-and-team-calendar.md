# Tutorial 17: approver page and team calendar

![The approver page in English and Arabic](../images/tut-17.jpg)

## An approver page (for clients and organizations)

If someone else must say yes before a post goes out (a client, a manager, a committee), Content Studio can give them their own small page instead of a chain of messages.

1. When a post for that profile reaches approval, Claude asks once: **"Want a page your approver can tap yes on?"** Say **yes**.
2. Claude makes a page called **Approvals: <brand>**. Open it, tap **Share**, and add your approver as a **Contributor**. People outside your organization join as guests.
3. Your approver sees each waiting post: the slides, the caption, the time and the channels, in English or Arabic. They tap **Approve**, or **Request changes** and write what should change.
4. Say **"continue"**. Claude reads the answer: approved posts move on, and requested changes go back to the script or the design. You see "Waiting for approver", "Approver said yes" or "Approver asked for changes" on the brief in your Studio Hub.

The approver only ever sees the posts waiting for that brand: never your Studio Hub, your other profiles or other briefs. Nothing is posted until the post is approved.

## A Postiz team calendar (optional)

Posting works without it. If your team already keeps a calendar in [Postiz](https://postiz.com) (free and open source when you host it yourself), Claude can put approved posts there too.

1. Say **"put my posts on Postiz"**.
2. Give Claude your Postiz API address and an API key from **Postiz > Settings > Public API**. The key is used only for that command and is never saved.
3. Claude does a dry run first, then schedules the post on every channel connected in Postiz and tells you which ones it skipped.

Postiz Cloud is a paid service; Content Studio never needs it.
