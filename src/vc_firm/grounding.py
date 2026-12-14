"""Finds numbers in a report that appear in none of its sources.

Language models invent convincing figures. This check is plain code, so it cannot.
"""
import re

NUMBER = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?")
LIST_MARKER = re.compile(r"^\s*(?:#+\s*)?\d+[.)]\s", re.M)


def _numbers(text: str) -> set[str]:
    found = set()
    for m in NUMBER.findall(LIST_MARKER.sub("", text)):
        n = m.replace(",", "").replace("−", "-").lstrip("-")
        found.add(n.rstrip("0").rstrip(".") if "." in n else n)
    return found


def unsupported_numbers(report: str, sources: list[str]) -> list[str]:
    known = set().union(*(_numbers(s) for s in sources)) if sources else set()
    return sorted(_numbers(report) - known, key=float)


def warning(report: str, sources: list[str]) -> str:
    bad = unsupported_numbers(report, sources)
    if not bad:
        return "\n\n---\n**Number check:** every figure above appears in the pitch or the research."
    return ("\n\n---\n**Number check: do not trust these figures.** They appear in neither the pitch "
            "nor the research, so the model probably invented them: " + ", ".join(bad) + ".")
