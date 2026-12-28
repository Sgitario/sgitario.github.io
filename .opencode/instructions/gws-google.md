# Google Workspace — use `gws`, never browser Gmail access

For Gmail (and Drive/Calendar if enabled):

1. Use the **`gws` CLI**. Setup and troubleshooting:
   `.opencode/docs/google-oauth-setup.md`. Credentials live under
   `~/.config/gws/` — never in `.envrc`, chat, or the repository.
2. **Never** open or access Gmail through Chrome, Safari, the in-app browser,
   or any other browser. Do not use a browser as a fallback when `gws` is
   unavailable.
3. Typical commands:
   - `gws gmail users messages list --params '{"userId":"me","maxResults":5}'`
   - `gws gmail users messages list --params '{"userId":"me","q":"<query>","maxResults":5}'`
   - `gws gmail users messages get --params '{"userId":"me","id":"<id>","format":"full"}'`
   - `gws auth status` when auth fails
4. For full workflows (searching, reading, sending, digests) load the
   **gws-gmail** skill (`@gws-gmail`).

If `gws` is missing, unavailable, or auth fails, report the blocker and point
to `.opencode/docs/google-oauth-setup.md` — do not fall back to a browser or
to any Google MCP tools.
