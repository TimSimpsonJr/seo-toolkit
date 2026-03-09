# Setup

## Basic Usage (No Setup Required)

The SEO Toolkit works out of the box for strategy planning, site auditing, and content creation. These features use Claude's built-in WebSearch and WebFetch tools to gather live data from the web.

Run any of these immediately:

- `/seo-plan` -- strategy and keyword mapping
- `/seo-audit` -- technical, content, and competitive analysis
- `/seo-content` -- SEO-optimized content with brand voice

No API keys, no credentials, no dependencies.

---

## Google Search Console (for Gap Analysis)

Gap analysis requires real ranking data from Google Search Console. This involves a one-time setup of Google Cloud credentials and Python dependencies.

### 1. Create a Google Cloud Project

1. Go to [console.cloud.google.com](https://console.cloud.google.com)
2. Create a new project (free tier is sufficient)
3. Enable the **Google Search Console API** from the API Library

### 2. Create OAuth Credentials

1. In the Google Cloud Console, go to **APIs & Services > Credentials**
2. Click **Create Credentials > OAuth client ID**
3. Select **Desktop app** as the application type
4. Name it anything (e.g., "SEO Toolkit")
5. Download the JSON file and save it as `credentials.json` in the project root

The `credentials.json` file is already in `.gitignore` and will not be committed.

### 3. Install Python Dependencies

Python 3.12+ is required. Install the GSC client libraries:

```bash
pip install -r scripts/requirements.txt
```

This installs:
- `google-api-python-client` -- GSC API client
- `google-auth-httplib2` -- HTTP transport for authentication
- `google-auth-oauthlib` -- OAuth 2.0 flow for desktop apps

### 4. Authenticate

The first time you run gap analysis, the script opens a browser window for Google OAuth consent. Sign in with the Google account that has access to your Search Console property.

After authorization, a `token.pickle` file is saved in the project root. Subsequent runs use this token automatically. The token file is also in `.gitignore`.

### 5. Run Gap Analysis

Once authenticated, use the gap analysis skill:

```
/seo-audit  (then ask for gap analysis)
```

Or run the script directly:

```bash
python scripts/gap_finder.py --site "https://yoursite.com" --days 90
```

---

## Apify (Optional, for Large-Scale Crawling)

Apify provides web scraping actors that can crawl entire sites at scale. The free tier (49 actor runs/month) is enough for most use cases. This integration is entirely optional.

### 1. Create an Apify Account

Sign up at [apify.com](https://apify.com). The free tier works.

### 2. Get Your API Token

Go to **Settings > Integrations** in the Apify console and copy your API token.

### 3. Update .mcp.json

Open `.mcp.json` in the project root and add your token:

```json
{
  "mcpServers": {
    "apify": {
      "command": "npx",
      "args": ["-y", "@apify/actors-mcp-server"],
      "env": {
        "APIFY_TOKEN": "your-token-here"
      }
    }
  }
}
```

Without a valid token, the Apify MCP server will not authenticate and actor calls will fail.

### 4. Verify

Claude Code will automatically start the Apify MCP server when the plugin is loaded. You can verify by asking Claude to list available Apify actors.
