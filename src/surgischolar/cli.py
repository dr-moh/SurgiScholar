"""SurgiScholar CLI - AI-powered surgical education via NotebookLM."""

import asyncio
import subprocess
import sys

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from .topics import list_topics, get_topic

console = Console()


def run(coro):
    return asyncio.get_event_loop().run_until_complete(coro)


def get_client():
    try:
        from notebooklm import NotebookLMClient

        return run(NotebookLMClient.from_storage())
    except Exception as exc:
        console.print(f"[red]Authentication error:[/red] {exc}")
        console.print("Run [bold]notebooklm login[/bold] to authenticate first.")
        sys.exit(1)


@click.group()
@click.version_option()
def main():
    """SurgiScholar - AI-powered surgical education built on NotebookLM.

    Create study notebooks, generate quizzes, podcasts, and flashcards
    for surgical procedures and medical education.
    """


@main.command()
def login():
    """Authenticate with Google NotebookLM."""
    subprocess.run(["notebooklm", "login"], check=True)


# ---------------------------------------------------------------------------
# Notebook management
# ---------------------------------------------------------------------------


@main.command("list")
def list_notebooks():
    """List all SurgiScholar notebooks."""
    client = get_client()

    async def _list():
        async with client:
            return await client.notebooks.list()

    notebooks = run(_list())
    if not notebooks:
        console.print("No notebooks found. Use [bold]surgischolar create[/bold] to get started.")
        return

    table = Table(title="SurgiScholar Notebooks", show_lines=True)
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Title", style="bold")
    table.add_column("Created", style="cyan")

    for nb in notebooks:
        created = nb.create_time.strftime("%Y-%m-%d") if nb.create_time else "-"
        table.add_row(nb.id, nb.title, created)

    console.print(table)


@main.command()
@click.argument("title")
@click.option("--topic", "-t", help="Slug of a built-in surgical topic (see: surgischolar topics)")
@click.option("--description", "-d", default="", help="Notebook description")
@click.option(
    "--add-sources/--no-sources",
    default=True,
    help="Auto-add default sources for built-in topics (default: true)",
)
def create(title, topic, description, add_sources):
    """Create a new surgical study notebook.

    TITLE is the display name of the notebook.

    Examples:

      surgischolar create "Appendectomy Study"

      surgischolar create "Lap Chole Review" --topic cholecystectomy
    """
    client = get_client()

    surgical_topic = get_topic(topic) if topic else None
    if topic and not surgical_topic:
        console.print(f"[yellow]Warning:[/yellow] Unknown topic '{topic}'. Use 'surgischolar topics' to see available topics.")

    desc = description or (surgical_topic.description if surgical_topic else "")

    async def _create():
        async with client:
            nb = await client.notebooks.create(title=title, description=desc)
            console.print(Panel(
                f"[bold green]Notebook created![/bold green]\n"
                f"ID: [cyan]{nb.id}[/cyan]\n"
                f"Title: {nb.title}",
                title="SurgiScholar",
            ))

            if surgical_topic and add_sources and surgical_topic.default_sources:
                console.print(f"Adding {len(surgical_topic.default_sources)} default source(s) for [bold]{surgical_topic.name}[/bold]...")
                for url in surgical_topic.default_sources:
                    try:
                        src = await client.sources.add_url(nb.id, url)
                        console.print(f"  [green]✓[/green] {url} → {src.title or src.id}")
                    except Exception as exc:
                        console.print(f"  [yellow]⚠[/yellow] Could not add {url}: {exc}")

            return nb.id

    run(_create())


@main.command()
@click.argument("notebook_id")
@click.argument("url")
def add(notebook_id, url):
    """Add a source URL to a notebook.

    \b
    Examples:
      surgischolar add <notebook-id> https://pubmed.ncbi.nlm.nih.gov/12345678/
      surgischolar add <notebook-id> https://www.youtube.com/watch?v=...
    """
    client = get_client()

    async def _add():
        async with client:
            console.print(f"Adding source: {url}")
            src = await client.sources.add_url(notebook_id, url, wait=True)
            console.print(f"[green]✓[/green] Added: {src.title or src.id}")

    run(_add())


@main.command()
@click.argument("notebook_id")
@click.argument("file_path", type=click.Path(exists=True))
def add_file(notebook_id, file_path):
    """Add a local file (PDF, etc.) to a notebook."""
    client = get_client()

    async def _add():
        async with client:
            console.print(f"Uploading: {file_path}")
            src = await client.sources.add_file(notebook_id, file_path, wait=True)
            console.print(f"[green]✓[/green] Uploaded: {src.title or src.id}")

    run(_add())


@main.command()
@click.argument("notebook_id")
def sources(notebook_id):
    """List sources in a notebook."""
    client = get_client()

    async def _list():
        async with client:
            return await client.sources.list(notebook_id)

    srcs = run(_list())
    if not srcs:
        console.print("No sources in this notebook.")
        return

    table = Table(title="Sources", show_lines=True)
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Title")
    table.add_column("Type", style="cyan")
    table.add_column("Status")

    for src in srcs:
        status_color = "green" if str(src.status) == "complete" else "yellow"
        table.add_row(src.id, src.title or "-", str(src.kind), f"[{status_color}]{src.status}[/{status_color}]")

    console.print(table)


# ---------------------------------------------------------------------------
# Content generation
# ---------------------------------------------------------------------------


@main.command()
@click.argument("notebook_id")
@click.option("--difficulty", type=click.Choice(["easy", "medium", "hard"]), default=None)
@click.option("--quantity", type=click.Choice(["few", "some", "many"]), default=None)
@click.option("--instructions", "-i", default=None, help="Custom instructions for the quiz")
@click.option("--output", "-o", default=None, help="Save quiz to file (JSON)")
@click.option("--wait/--no-wait", default=True, help="Wait for generation to complete")
def quiz(notebook_id, difficulty, quantity, instructions, output, wait):
    """Generate a surgical quiz from a notebook.

    \b
    Example:
      surgischolar quiz <notebook-id> --difficulty hard --quantity many
    """
    from notebooklm import QuizDifficulty, QuizQuantity

    difficulty_map = {"easy": QuizDifficulty.EASY, "medium": QuizDifficulty.MEDIUM, "hard": QuizDifficulty.HARD}
    quantity_map = {"few": QuizQuantity.FEW, "some": QuizQuantity.SOME, "many": QuizQuantity.MANY}

    client = get_client()

    async def _generate():
        async with client:
            console.print("[cyan]Generating quiz...[/cyan]")
            status = await client.artifacts.generate_quiz(
                notebook_id,
                instructions=instructions,
                difficulty=difficulty_map.get(difficulty) if difficulty else None,
                quantity=quantity_map.get(quantity) if quantity else None,
            )
            if wait:
                console.print("Waiting for completion (this may take a few minutes)...")
                status = await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            console.print(f"[green]✓[/green] Quiz generated — task ID: {status.task_id}")
            if output:
                path = await client.artifacts.download_quiz(notebook_id, output, output_format="json")
                console.print(f"Saved to: {path}")

    run(_generate())


@main.command()
@click.argument("notebook_id")
@click.option("--difficulty", type=click.Choice(["easy", "medium", "hard"]), default=None)
@click.option("--quantity", type=click.Choice(["few", "some", "many"]), default=None)
@click.option("--instructions", "-i", default=None, help="Custom instructions")
@click.option("--output", "-o", default=None, help="Save flashcards to file (JSON)")
@click.option("--wait/--no-wait", default=True)
def flashcards(notebook_id, difficulty, quantity, instructions, output, wait):
    """Generate surgical flashcards from a notebook.

    \b
    Example:
      surgischolar flashcards <notebook-id> --quantity many
    """
    from notebooklm import QuizDifficulty, QuizQuantity

    difficulty_map = {"easy": QuizDifficulty.EASY, "medium": QuizDifficulty.MEDIUM, "hard": QuizDifficulty.HARD}
    quantity_map = {"few": QuizQuantity.FEW, "some": QuizQuantity.SOME, "many": QuizQuantity.MANY}

    client = get_client()

    async def _generate():
        async with client:
            console.print("[cyan]Generating flashcards...[/cyan]")
            status = await client.artifacts.generate_flashcards(
                notebook_id,
                instructions=instructions,
                difficulty=difficulty_map.get(difficulty) if difficulty else None,
                quantity=quantity_map.get(quantity) if quantity else None,
            )
            if wait:
                console.print("Waiting for completion...")
                status = await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            console.print(f"[green]✓[/green] Flashcards generated — task ID: {status.task_id}")
            if output:
                path = await client.artifacts.download_flashcards(notebook_id, output, output_format="json")
                console.print(f"Saved to: {path}")

    run(_generate())


@main.command()
@click.argument("notebook_id")
@click.option("--instructions", "-i", default=None, help="Custom instructions for the podcast")
@click.option("--output", "-o", default=None, help="Save audio to file (MP3)")
@click.option("--wait/--no-wait", default=False, help="Wait for completion (audio takes 10-20 min)")
def podcast(notebook_id, instructions, output, wait):
    """Generate a surgical topic audio overview (podcast).

    Audio generation typically takes 10-20 minutes.

    \b
    Example:
      surgischolar podcast <notebook-id> -i "Focus on complications and management"
    """
    client = get_client()

    async def _generate():
        async with client:
            console.print("[cyan]Generating audio overview...[/cyan]")
            console.print("[dim]Note: Audio generation takes 10-20 minutes.[/dim]")
            status = await client.artifacts.generate_audio(notebook_id, instructions=instructions)
            console.print(f"[green]✓[/green] Audio generation started — task ID: {status.task_id}")
            if wait:
                console.print("Waiting for completion...")
                status = await client.artifacts.wait_for_completion(
                    notebook_id, status.task_id, timeout=1800.0
                )
                console.print("[green]✓[/green] Audio ready!")
                if output:
                    path = await client.artifacts.download_audio(notebook_id, output)
                    console.print(f"Saved to: {path}")
            else:
                console.print("Use [bold]surgischolar download[/bold] to retrieve the audio once ready.")

    run(_generate())


@main.command("study-guide")
@click.argument("notebook_id")
@click.option("--instructions", "-i", default=None)
@click.option("--output", "-o", default=None, help="Save study guide to file")
@click.option("--wait/--no-wait", default=True)
def study_guide(notebook_id, instructions, output, wait):
    """Generate a surgical study guide from a notebook."""
    client = get_client()

    async def _generate():
        async with client:
            console.print("[cyan]Generating study guide...[/cyan]")
            status = await client.artifacts.generate_study_guide(
                notebook_id, extra_instructions=instructions
            )
            if wait:
                console.print("Waiting for completion...")
                status = await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            console.print(f"[green]✓[/green] Study guide generated — task ID: {status.task_id}")
            if output:
                path = await client.artifacts.download_report(notebook_id, output)
                console.print(f"Saved to: {path}")

    run(_generate())


@main.command()
@click.argument("notebook_id")
@click.option("--instructions", "-i", default=None)
@click.option("--output", "-o", default=None, help="Save slide deck to file (PDF or PPTX)")
@click.option("--format", "fmt", type=click.Choice(["pdf", "pptx"]), default="pdf")
@click.option("--wait/--no-wait", default=True)
def slides(notebook_id, instructions, output, fmt, wait):
    """Generate a surgical slide deck from a notebook."""
    client = get_client()

    async def _generate():
        async with client:
            console.print("[cyan]Generating slide deck...[/cyan]")
            status = await client.artifacts.generate_slide_deck(
                notebook_id, instructions=instructions
            )
            if wait:
                console.print("Waiting for completion...")
                status = await client.artifacts.wait_for_completion(notebook_id, status.task_id)
            console.print(f"[green]✓[/green] Slides generated — task ID: {status.task_id}")
            if output:
                path = await client.artifacts.download_slide_deck(notebook_id, output, output_format=fmt)
                console.print(f"Saved to: {path}")

    run(_generate())


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------


@main.command()
@click.argument("notebook_id")
@click.argument("question")
def chat(notebook_id, question):
    """Ask a clinical question about the notebook content.

    \b
    Example:
      surgischolar chat <notebook-id> "What are the key steps in a laparoscopic appendectomy?"
    """
    client = get_client()

    async def _ask():
        async with client:
            result = await client.chat.ask(notebook_id, question)
            console.print(Panel(
                Text(result.answer),
                title="[bold cyan]SurgiScholar Answer[/bold cyan]",
                border_style="cyan",
            ))

    run(_ask())


@main.command("chat-history")
@click.argument("notebook_id")
@click.option("--limit", default=10, show_default=True)
def chat_history(notebook_id, limit):
    """Show chat history for a notebook."""
    client = get_client()

    async def _history():
        async with client:
            return await client.chat.get_history(notebook_id, limit=limit)

    history = run(_history())
    if not history:
        console.print("No chat history found.")
        return

    for i, (question, answer) in enumerate(history, 1):
        console.print(f"[bold cyan]Q{i}:[/bold cyan] {question}")
        console.print(f"[dim]A{i}:[/dim] {answer[:300]}{'...' if len(answer) > 300 else ''}\n")


# ---------------------------------------------------------------------------
# Artifacts
# ---------------------------------------------------------------------------


@main.command()
@click.argument("notebook_id")
def artifacts(notebook_id):
    """List all generated artifacts in a notebook."""
    client = get_client()

    async def _list():
        async with client:
            return await client.artifacts.list(notebook_id)

    arts = run(_list())
    if not arts:
        console.print("No artifacts found. Generate content with quiz, podcast, flashcards, etc.")
        return

    table = Table(title="Artifacts", show_lines=True)
    table.add_column("ID", style="dim", no_wrap=True)
    table.add_column("Title")
    table.add_column("Type", style="cyan")

    for art in arts:
        table.add_row(art.id, art.title or "-", str(art.kind))

    console.print(table)


@main.command()
@click.argument("notebook_id")
@click.argument("artifact_type", type=click.Choice(["audio", "video", "quiz", "flashcards", "slides", "report", "infographic"]))
@click.argument("output_path")
@click.option("--artifact-id", default=None, help="Specific artifact ID (uses latest if omitted)")
def download(notebook_id, artifact_type, output_path, artifact_id):
    """Download a generated artifact.

    \b
    ARTIFACT_TYPE: audio | video | quiz | flashcards | slides | report | infographic
    OUTPUT_PATH:   local path to save the file

    Example:
      surgischolar download <notebook-id> audio lecture.mp3
      surgischolar download <notebook-id> quiz questions.json
    """
    client = get_client()

    download_map = {
        "audio": lambda c, nb, out, aid: c.artifacts.download_audio(nb, out, artifact_id=aid),
        "video": lambda c, nb, out, aid: c.artifacts.download_video(nb, out, artifact_id=aid),
        "quiz": lambda c, nb, out, aid: c.artifacts.download_quiz(nb, out, artifact_id=aid),
        "flashcards": lambda c, nb, out, aid: c.artifacts.download_flashcards(nb, out, artifact_id=aid),
        "slides": lambda c, nb, out, aid: c.artifacts.download_slide_deck(nb, out, artifact_id=aid),
        "report": lambda c, nb, out, aid: c.artifacts.download_report(nb, out, artifact_id=aid),
        "infographic": lambda c, nb, out, aid: c.artifacts.download_infographic(nb, out, artifact_id=aid),
    }

    async def _download():
        async with client:
            console.print(f"Downloading {artifact_type}...")
            path = await download_map[artifact_type](client, notebook_id, output_path, artifact_id)
            console.print(f"[green]✓[/green] Saved to: {path}")

    run(_download())


# ---------------------------------------------------------------------------
# Topics reference
# ---------------------------------------------------------------------------


@main.command()
def topics():
    """List built-in surgical topics with default learning resources."""
    all_topics = list_topics()

    table = Table(title="Built-in Surgical Topics", show_lines=True)
    table.add_column("Slug", style="bold cyan")
    table.add_column("Topic")
    table.add_column("Tags", style="dim")
    table.add_column("Sources", justify="center")

    for topic in all_topics:
        slug = topic.name.lower().replace(" ", "-")
        # find matching slug
        from .topics import SURGICAL_TOPICS
        for k, v in SURGICAL_TOPICS.items():
            if v is topic:
                slug = k
                break
        table.add_row(
            slug,
            topic.name,
            ", ".join(topic.tags),
            str(len(topic.default_sources)),
        )

    console.print(table)
    console.print("\nUse a slug with [bold]surgischolar create --topic <slug>[/bold]")
