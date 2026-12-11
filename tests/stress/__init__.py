"""Stress profiles: scenes that are hostile on purpose.

Each profile is a *plan* (a dict) plus a builder that turns it into a ``Scene``.
The plan is testable headless; the build needs a GPU, so the runner is a script
rather than a pytest case.
"""
