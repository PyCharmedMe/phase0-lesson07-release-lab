"""New in v1.2: a report feature that relies on a missing packaged template.

This is an intentional classroom incident. Do not fix the Python in the student lab;
restore the last verified release while the development team investigates.
"""

from pathlib import Path


def generate_report(lessons):
    template_path = Path(__file__).resolve().parent.parent / "templates" / "progress-report.html"
    # BUG: The report feature depends on a template that was not included in
    # the v1.2 artifact. Clicking the button triggers FileNotFoundError.
    template = template_path.read_text(encoding="utf-8")
    completed = sum(item["completed"] for item in lessons)
    return template.replace("{{COMPLETED}}", str(completed)).replace("{{TOTAL}}", str(len(lessons)))
