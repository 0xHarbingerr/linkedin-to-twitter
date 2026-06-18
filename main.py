#!/usr/bin/env python3
"""LinkedIn → Twitter/X repurposing CLI tool."""

import sys
import os
import anthropic
import pyperclip
from rich.console import Console
from rich.columns import Columns
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text

console = Console()

SYSTEM_PROMPT = """You are a ghostwriter who helps repurpose LinkedIn content into authentic long-form X (Twitter) posts.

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

Return ONLY the tweet text. No preamble, no explanation, no quotes around it."""

def get_linkedin_post() -> str:
    console.print(
        Panel(
            "[bold]Paste your LinkedIn post below.[/bold]\n"
            "When done, type [yellow]END[/yellow] on its own line and press Enter.",
            title="[cyan]LinkedIn → X[/cyan]",
            border_style="cyan",
        )
    )
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def draft_tweet(linkedin_post: str) -> str:
    client = anthropic.Anthropic()
    console.print("\n[dim]Drafting tweet...[/dim]")

    with client.messages.stream(
        model="claude-opus-4-8",
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Repurpose this LinkedIn post as a long-form X post in my voice:\n\n{linkedin_post}",
            }
        ],
    ) as stream:
        tweet = stream.get_final_message()

    # Extract text from content blocks (skip thinking blocks)
    text_blocks = [
        block.text
        for block in tweet.content
        if hasattr(block, "text")
    ]
    return "\n".join(text_blocks).strip()


def show_side_by_side(linkedin_post: str, tweet: str) -> None:
    left = Panel(
        Text(linkedin_post, overflow="fold"),
        title="[bold blue]LinkedIn Post[/bold blue]",
        border_style="blue",
        width=console.width // 2 - 2,
    )
    right = Panel(
        Text(tweet, overflow="fold"),
        title="[bold green]Draft Tweet[/bold green]",
        border_style="green",
        width=console.width // 2 - 2,
    )
    console.print(Columns([left, right], equal=True, expand=True))


def edit_tweet(tweet: str) -> str:
    console.print(
        "\n[bold]Edit options:[/bold]"
        "\n  [yellow]e[/yellow]  Open in editor (uses $EDITOR)"
        "\n  [yellow]r[/yellow]  Re-draft from scratch"
        "\n  [yellow]p[/yellow]  Paste replacement"
        "\n  [yellow]c[/yellow]  Copy as-is and exit"
        "\n  [yellow]q[/yellow]  Quit without copying"
    )

    while True:
        choice = Prompt.ask("[cyan]Choice[/cyan]", choices=["e", "r", "p", "c", "q"], default="c")

        if choice == "c":
            return tweet

        elif choice == "q":
            console.print("[dim]Exiting without copying.[/dim]")
            sys.exit(0)

        elif choice == "e":
            import tempfile, subprocess
            editor = os.environ.get("EDITOR", "notepad" if sys.platform == "win32" else "nano")
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".txt", delete=False, encoding="utf-8"
            ) as f:
                f.write(tweet)
                tmp_path = f.name
            try:
                subprocess.run([editor, tmp_path], check=True)
                with open(tmp_path, encoding="utf-8") as f:
                    tweet = f.read().strip()
            finally:
                os.unlink(tmp_path)
            console.print("\n[green]Updated tweet loaded.[/green]")
            show_side_by_side_compact(tweet)
            continue

        elif choice == "r":
            console.print("[dim]Re-drafting...[/dim]")
            return None  # signal caller to re-draft

        elif choice == "p":
            console.print("Paste your replacement tweet. Type [yellow]END[/yellow] on its own line when done:")
            lines = []
            while True:
                try:
                    line = input()
                except EOFError:
                    break
                if line.strip() == "END":
                    break
                lines.append(line)
            tweet = "\n".join(lines).strip()
            console.print("\n[green]Replacement loaded.[/green]")
            show_side_by_side_compact(tweet)
            continue


def show_side_by_side_compact(tweet: str) -> None:
    console.print(Panel(Text(tweet, overflow="fold"), title="[bold green]Current Tweet[/bold green]", border_style="green"))


def main():
    linkedin_post = get_linkedin_post()
    if not linkedin_post:
        console.print("[red]No content pasted. Exiting.[/red]")
        sys.exit(1)

    tweet = draft_tweet(linkedin_post)
    show_side_by_side(linkedin_post, tweet)

    while True:
        result = edit_tweet(tweet)
        if result is None:
            # Re-draft requested
            tweet = draft_tweet(linkedin_post)
            show_side_by_side(linkedin_post, tweet)
        else:
            tweet = result
            break

    pyperclip.copy(tweet)
    char_count = len(tweet)
    console.print(
        f"\n[bold green]Copied to clipboard![/bold green] "
        f"[dim]({char_count:,} characters)[/dim]"
    )


if __name__ == "__main__":
    main()
