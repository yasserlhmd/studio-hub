# Usage stats

GitHub keeps traffic for 14 days only. A weekly scheduled task runs `stats/save_traffic.py` and merges it into `stats/traffic.json` so history is kept. Clones include CI runs and Claude cloud sessions, so they overstate real installs.
