import re
from pathlib import Path

_SHA_PINNED_USES_RE = re.compile(
    r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}(?:\s+#.*)?$"
)


def test_pypi_publish_is_manual_and_disabled_by_default() -> None:
    workflow = (
        Path(__file__).parents[1] / ".github/workflows/publish.yml"
    ).read_text(encoding="utf-8")

    events = workflow.split("jobs:", 1)[0]
    assert "  release:" not in events
    assert "  workflow_dispatch:\n    inputs:\n      publish_pypi:" in events
    assert "        type: boolean\n        default: false" in events

    job = workflow.split("  build-and-publish:", 1)[1]
    assert (
        "if: github.event_name == 'workflow_dispatch' "
        "&& inputs.publish_pypi == true"
    ) in job
    assert "    permissions:\n      contents: read\n" in job
    assert "      id-token: write" in job
    assert "  id-token: write" not in events


def test_pypi_publish_actions_are_sha_pinned_and_checkout_disables_creds() -> None:
    workflow = (
        Path(__file__).parents[1] / ".github/workflows/publish.yml"
    ).read_text(encoding="utf-8")

    uses_targets = re.findall(
        r"^\s*(?:-\s*)?uses:\s*(.+?)\s*$", workflow, flags=re.MULTILINE
    )
    assert len(uses_targets) >= 3
    for target in uses_targets:
        assert _SHA_PINNED_USES_RE.match(target), (
            f"Workflow action must be pinned to a 40-char commit SHA: {target!r}"
        )

    checkout_match = re.search(
        r"-\s+uses:\s+actions/checkout@[0-9a-f]{40}.*?(?=\n\s*-\s+(?:uses|name):|\Z)",
        workflow,
        flags=re.DOTALL,
    )
    assert checkout_match is not None
    assert "persist-credentials: false" in checkout_match.group(0)
