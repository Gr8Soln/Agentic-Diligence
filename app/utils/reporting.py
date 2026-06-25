"""
Report serialisation and file I/O.

Every pipeline mode finishes by calling ``save_report``, which writes a
markdown file to ``reports/``.  The ``render_output`` helper normalises
the varied shapes of AgentSpan's ``result.output`` into a flat string.
"""

from pathlib import Path

from app.config.settings import REPORTS_DIR
from app.utils.formatting import slugify, timestamp_tag


def render_output(output) -> str:
    """
    Convert an AgentSpan execution output into a clean markdown string.

    Handles three shapes:

    * A plain ``str`` — returned unchanged.
    * A ``dict`` with ``result`` and optional ``subResults`` — merged
      into a single document with section headers for each sub-result.
    * Anything else — stringified via ``str()``.

    Parameters
    ----------
    output : str | dict | Any
        Raw output from ``ExecutionResult.output``.

    Returns
    -------
    str
        Markdown document.
    """
    if isinstance(output, str):
        return output

    if not isinstance(output, dict):
        return str(output)

    sections = []

    main = output.get("result")
    if main:
        sections.append(str(main).strip())

    sub_results = output.get("subResults") or {}
    for name, body in sub_results.items():
        if body:
            sections.append(f"## {name.title()}\n\n{str(body).strip()}")

    return "\n\n---\n\n".join(sections) if sections else str(output)


def save_report(mode: str, topic: str, output, score: float | None = None) -> Path:
    """
    Serialise the pipeline output to a markdown file under ``reports/``.

    The filename follows the convention ``<mode>-<slug>-<timestamp>.md``
    so runs are never silently overwritten.

    Parameters
    ----------
    mode : str
        Pipeline mode name (``sequential``, ``parallel``, ``nested``).
    topic : str
        Startup or company name that was analysed.
    output : str | dict | Any
        Raw pipeline output (passed through ``render_output``).
    score : float | None
        Optional final investment score to include in the header.

    Returns
    -------
    Path
        Filesystem path of the saved report.
    """
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / f"{mode}-{slugify(topic)}-{timestamp_tag()}.md"

    body = render_output(output)
    score_line = f"\n_Investment score: **{score}/10**_" if score is not None else ""
    path.write_text(f"# Investment Memo: {topic}\n\n_Mode: {mode}_{score_line}\n\n{body}\n")

    return path
