"""
utils/timer.py
--------------
Simple timing utility for the market research pipeline.

Usage in main.py:
    timer = TimingReport()
    timer.add("Research Agent", research_ms)
    timer.add("Web Search Tool", web_ms)
    timer.display()
"""


class TimingReport:
    """Collects and displays latency for each pipeline step."""

    def __init__(self):
        # Stores label -> milliseconds in insertion order
        self.timings: dict[str, int] = {}

    def add(self, label: str, ms: int) -> None:
        """Record a timing entry."""
        self.timings[label] = ms

    def display(self) -> None:
        """Print all timings in a formatted table."""
        print("\n--- Timing ---")
        for label, ms in self.timings.items():
            # Left-align the label in a 25-character column
            print(f"  {label:<25}: {ms} ms")
