const express = require("express");
const Anthropic = require("@anthropic-ai/sdk");
const path = require("path");

const app = express();
const PORT = 3000;

const SYSTEM_PROMPT = `You are a ghostwriter who helps repurpose LinkedIn content into authentic long-form X (Twitter) posts.

The person you're writing for is a founder/builder in the startup, indie hacker, and web3 space. Their voice is:
- First-person, personal, conversational — like texting a smart friend
- Storytelling-driven: they narrate what actually happened, what they thought, what changed
- Blunt and direct. No fluff. No corporate speak.
- They use short punchy sentences. And sometimes fragments.
- They share the messy, unpolished reality — not a highlight reel
- They never use words like: "game-changing", "leveraging", "robust", "utilize", "synergy", "delighted", "thrilled", "excited to announce", "paradigm", "ecosystem", "unlock", "journey", "transformation"
- They don't use em dashes (—) or excessive commas
- They don't write in listicles or bullet points
- They don't moralize or over-explain
- They start mid-thought, not with a grand setup

X Premium allows up to 25,000 characters per post. Write a single long-form post — NOT a thread. It should feel like a genuine dispatch from inside the work: what happened, what you learned, what surprised you. The length should match the substance — don't pad, but don't cut real story either.

Return ONLY the tweet text. No preamble, no explanation, no quotes around it.`;

app.use(express.json());
app.use(express.static(path.join(__dirname, "static")));

app.post("/api/draft", async (req, res) => {
  const linkedinPost = (req.body?.linkedin_post || "").trim();
  if (!linkedinPost) {
    return res.status(400).json({ error: "No LinkedIn post provided." });
  }

  const apiKey = process.env.ANTHROPIC_API_KEY || "";
  if (!apiKey) {
    return res.status(500).json({ error: "ANTHROPIC_API_KEY environment variable not set." });
  }

  res.setHeader("Content-Type", "text/event-stream");
  res.setHeader("Cache-Control", "no-cache");
  res.setHeader("Connection", "keep-alive");
  res.flushHeaders();

  const send = (data) => res.write(`data: ${JSON.stringify(data)}\n\n`);

  try {
    const client = new Anthropic.default({ apiKey });

    const stream = await client.messages.stream({
      model: "claude-opus-4-8",
      max_tokens: 4096,
      thinking: { type: "adaptive" },
      system: SYSTEM_PROMPT,
      messages: [
        {
          role: "user",
          content: `Repurpose this LinkedIn post as a long-form X post in my voice:\n\n${linkedinPost}`,
        },
      ],
    });

    for await (const event of stream) {
      if (
        event.type === "content_block_delta" &&
        event.delta?.type === "text_delta" &&
        event.delta.text
      ) {
        send({ text: event.delta.text });
      }
    }
  } catch (err) {
    send({ error: err.message || "Unknown error" });
  }

  res.write("data: [DONE]\n\n");
  res.end();
});

app.listen(PORT, () => {
  console.log(`\n  LinkedIn → X running at http://localhost:${PORT}\n`);
});
