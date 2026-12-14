import sys
from pathlib import Path

from vc_firm.crew import run_due_diligence


def run() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "startup_pitch.txt")
    if not path.exists():
        sys.exit(f"Could not find '{path}'. Create it and paste a pitch inside.")
    report, verdict = run_due_diligence(path.read_text(encoding="utf-8"))
    Path("due_diligence_report.md").write_text(report, encoding="utf-8")
    Path("partner_verdict.md").write_text(verdict, encoding="utf-8")
    print("\nSaved due_diligence_report.md and partner_verdict.md")


if __name__ == "__main__":
    run()
