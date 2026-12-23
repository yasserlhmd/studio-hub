# Troubleshooting

| Problem | What to do |
|---|---|
| The Studio Hub says "Open this page in Claude" | Open it from your Claude artifacts while signed in. Shared links open view-only. |
| "Saving is not available in this view" | You are viewing a shared copy. Open your own Studio Hub. |
| A button did nothing in chat | Buttons save to the page. Go back to chat and say "continue". |
| Arabic letters look disconnected or reversed in a file | Tell Claude which file and slide. Rendering uses a real browser for Arabic shaping, so this usually means an old file; ask Claude to re-render. |
| Captions show words in the wrong order | Update the plugin, then ask Claude to re-burn the captions. |
| "Speech model could not download" | The place Claude runs in blocked the download. Allow `huggingface.co` in Claude's settings (Settings, Capabilities), or Run the captions step on your computer (`pip install faster-whisper`), or send an SRT from your phone editor. |
| The voice sounds robotic | That's the draft voice: the real voice could not load. Make the final version on your computer, or record your own voice. |
| A cutout has rough edges | Shoot on a plain contrasting surface, or ask for `--alpha-matting` (finer, slower). Claude falls back to the original photo when the cutout looks poor. |
| The reminder did not arrive | Check your phone calendar for "Post: <topic>". If unsure, ask Claude to add it again. It never creates duplicates silently. |
| Results look wrong | Send clearer screenshots: the full insights screen, not cropped. Claude only uses numbers it can read. |
| Content Studio stays on an old version | Customize, Plugins, Content Studio marketplace menu, **Check for updates**. Still old: remove the marketplace, add `yasserlhmd/studio-hub` again and install. Your Studio Hub data is kept. |
| The hub looks outdated after a plugin update | Say "open my studio". Claude updates the page automatically and keeps all your data. |
| I want to start over for a brand | Say "edit my brand", or edit it on the Brands tab. Deleting a brand only happens when you ask. |

Still stuck? Open an issue on GitHub with what you asked, what happened, and a screenshot. Leave out private data.
