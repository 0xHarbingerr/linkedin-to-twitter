# linkedin-to-twitter

Repurpose LinkedIn posts as authentic long-form X (Twitter) posts using Claude.

## How it works

Paste a LinkedIn post into the web UI and Claude rewrites it in your voice — first-person, conversational, no corporate fluff — as a single long-form X post (up to 25,000 characters).

## Setup

```bash
# Install dependencies
npm install

# Set your Anthropic API key
export ANTHROPIC_API_KEY=your_key_here   # macOS/Linux
$env:ANTHROPIC_API_KEY="your_key_here"   # Windows PowerShell

# Start the server
npm start
```

Then open **http://localhost:3000** in your browser.

## Stack

- **Backend:** Node.js + Express, streaming SSE responses
- **AI:** Claude (`claude-opus-4-8`) via the Anthropic SDK
- **Frontend:** Vanilla HTML/CSS/JS in `static/index.html`
