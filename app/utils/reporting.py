from pathlib import Path

from app.config.settings import REPORTS_DIR
from app.utils.formatting import slugify, timestamp_tag


def render_output(output) -> str:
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
    REPORTS_DIR.mkdir(exist_ok=True)
    path = REPORTS_DIR / f"{mode}-{slugify(topic)}-{timestamp_tag()}.md"

    body = render_output(output)
    score_line = f"\n_Investment score: **{score}/10**_" if score is not None else ""
    path.write_text(f"# Investment Memo: {topic}\n\n_Mode: {mode}_{score_line}\n\n{body}\n")

    return path
