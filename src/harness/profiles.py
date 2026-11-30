from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .policy import Policy


@dataclass(frozen=True)
class Rule:
    render: Callable[[Policy], str]
    preflight: str
    architecture_section: str
    architecture_guidance: str
    checklist: tuple[str, ...]
    config_key: str | None = None
    defaults: tuple[tuple[str, object], ...] = ()
    requires_architecture_section: bool = True


@dataclass(frozen=True)
class Profile:
    rules: tuple[str, ...]
    checks: tuple[str, ...] = ()
    agent_scope: str = ""
    agent_note: str = ""


DEFAULT_OBJECT_MAX_BYTES = 1048576
DEFAULT_ASYNC_SECONDS = 3


def _object_storage(policy: Policy) -> str:
    limit = policy.database_object_max_bytes
    size = "1 MB (1,048,576 bytes)" if limit == DEFAULT_OBJECT_MAX_BYTES else f"{limit} bytes"
    return f"- Objects larger than {size} must use object storage; store only their metadata in the database."


def _background_work(policy: Policy) -> str:
    return (
        "- Decide whether the response needs the final result. Run slow or unpredictable work that can be "
        "acknowledged first in a queue and worker. Return a job ID promptly and provide a way to query "
        "status or results. Define concurrency limits, retries, cancellation, and failure reporting.\n"
        f"- Evaluate background execution when work is expected to exceed {policy.estimated_duration_max_seconds} seconds "
        "or has unpredictable duration. If it stays synchronous, explain why the response needs the final result "
        "and define a bounded end-to-end latency budget.\n"
        "- When a request repeatedly times out, identify what makes it slow and reassess whether it needs "
        "to wait for completion. Move work suitable for background execution to the queue instead of "
        "repeatedly increasing the request timeout."
    )


def _no_small_print_explanations(policy: Policy) -> str:
    return (
        "- Do not put information users need in order to understand or use the page into visually small or "
        "de-emphasized explanatory text. Present necessary copy at a normal readable size with clear hierarchy, "
        "or move it into an explicit empty, loading, error, or confirmation state. Remove explanatory text that "
        "does not help users complete their task."
    )


def _breadcrumb_navigation(policy: Policy) -> str:
    return (
        "- Do not use an independent “Back to previous level” button on every detail page as a substitute for "
        "breadcrumbs. Use the project breadcrumb component for hierarchy navigation. Show the complete hierarchy "
        "path from the home page or root module to the current page. Every ancestor node must link to its "
        "destination, the current page node must not be clickable, and navigation levels must match the actual "
        "route structure."
    )


def _table_row_actions(policy: Policy) -> str:
    return (
        "- Use icon-only buttons for actions inside table rows, such as View, Delete, and Cancel. "
        "Give each icon button an accessible name. Use the project's danger icon-button variant for "
        "Delete; do not use a solid red standard button."
    )


def _record_detail_navigation(policy: Policy) -> str:
    return (
        "- When a user selects View details in a data list, navigate to a dedicated detail page with its "
        "own route by default. Restore the list's filters, sorting, pagination, and scroll position on return. "
        "Reserve drawers, dialogs, and inline expansion for quick previews. Label the entry point as "
        "Preview and provide a way to open the full detail page."
    )


def _browser_verification(policy: Policy) -> str:
    return (
        "- Verify affected pages in a browser when changing layout, routing, or interaction. In environments "
        "without a desktop, prefer the project's existing headless browser tooling. Inspect the rendered "
        "layout and exercise changed interactions to verify their outcomes. If a browser cannot run, report "
        "which pages or interactions were not verified."
    )


RULES = {
    "object-storage": Rule(
        _object_storage,
        "Data model and storage choice",
        "Data and Storage",
        "Record the project's storage choices and where object metadata is kept.",
        (
            "Confirm objects above the configured limit use object storage and the database stores only their metadata.",
        ),
        config_key="storage",
        defaults=(("database_object_max_bytes", DEFAULT_OBJECT_MAX_BYTES),),
    ),
    "background-work": Rule(
        _background_work,
        "Asynchronous and concurrent strategy. Decide whether the response needs the final result. "
        "Explain the synchronous latency budget or the background job design.",
        "Asynchronous Work",
        "Record which responses need the final result, the expected latency budget, and the queue and worker in use.",
        (
            "Confirm slow or unpredictable work that can be acknowledged first gets a job ID and runs in the background.",
            "Confirm remaining synchronous work has a latency budget.",
            "Confirm background work has concurrency limits, retries, cancellation, and failure reporting.",
            "Confirm work suitable for background execution does not stay synchronous through repeated timeout increases.",
        ),
        config_key="asynchronous_work",
        defaults=(("estimated_duration_max_seconds", DEFAULT_ASYNC_SECONDS),),
    ),
    "no-small-print-explanations": Rule(
        _no_small_print_explanations,
        "Page copy and readability. Identify information users must know and decide whether it belongs in "
        "normal-size copy, an explicit UI state, or no interface at all.",
        "Page Copy and Readability",
        "Record the project's readable typography scale and where required explanations, conditions, and "
        "disclaimers are presented without relying on small print.",
        (
            "Confirm information required to understand or use the page is readable at normal body size or moved into a clear UI state.",
            "Confirm no important condition, limitation, or disclaimer is communicated only through small-print explanations.",
            "Confirm unnecessary explanatory copy is removed instead of visually de-emphasized.",
        ),
    ),
    "breadcrumb-navigation": Rule(
        _breadcrumb_navigation,
        "Navigation hierarchy. Identify the actual route structure, the home or root navigation starting point, each "
        "breadcrumb ancestor and its destination, and the non-clickable current page node.",
        "Breadcrumb Navigation",
        "Record the route hierarchy and breadcrumb component used by detail pages, including the navigation root, "
        "ancestor destinations, and the current page node.",
        (
            "Confirm detail-page hierarchy navigation uses breadcrumbs rather than an independent back button on every page.",
            "Confirm breadcrumbs show the complete hierarchy path from the home page or root module.",
            "Confirm every ancestor node links to its destination and the current page node is not clickable.",
            "Confirm navigation levels match the actual route structure.",
        ),
    ),
    "table-row-actions": Rule(
        _table_row_actions,
        "Table row actions. Identify which actions belong in each row and assign an icon and accessible name to each.",
        "Table Row Actions",
        "Record which icon-button component and danger variant the project uses for table row actions.",
        (
            "Confirm View, Delete, Cancel, and similar row actions use icon-only buttons with accessible names.",
            "Confirm Delete uses a danger icon button and no solid red standard button.",
        ),
        requires_architecture_section=False,
    ),
    "record-detail-navigation": Rule(
        _record_detail_navigation,
        "Record details. Identify the detail route, how list state is restored on return, and any quick preview entry point.",
        "Record Detail Navigation",
        "Record how detail routes identify a record, how list state is restored, and which views offer quick previews.",
        (
            "Confirm View details opens a dedicated detail route and returning restores the list state.",
            "Confirm drawers, dialogs, and inline expansion are labeled as previews and offer the full detail page.",
        ),
        requires_architecture_section=False,
    ),
    "browser-verification": Rule(
        _browser_verification,
        "Page verification. For layout, routing, or interaction changes, identify the pages and flows to verify.",
        "Page Verification",
        "Record how to run the project's browser checks, including headless mode if available.",
        (
            "Verify affected layouts, routes, and interactions in a browser.",
            "Prefer the project's existing headless browser tooling in environments without a desktop.",
            "If browser verification is unavailable, report the pages or interactions that remain unverified.",
        ),
        requires_architecture_section=False,
    ),
}

DEFAULT_PROFILE = "backend"
BACKEND_RULES = ("object-storage", "background-work")
FRONTEND_RULES = (
    "no-small-print-explanations",
    "breadcrumb-navigation",
    "table-row-actions",
    "record-detail-navigation",
    "browser-verification",
)
BACKEND_SCOPE = "For backend changes involving data storage, long request work, or async jobs"
BACKEND_NOTE = "Skip Harness for UI-only changes. For full-stack changes, apply the prompt to the backend portion."
FRONTEND_SCOPE = "For frontend changes involving page copy, layout, or component interaction"
FRONTEND_NOTE = "Skip Harness for backend-only changes. For full-stack changes, apply the prompt to the frontend portion."
PROFILES = {
    "backend": Profile(BACKEND_RULES, ("time-sleep", "large-database-field"), BACKEND_SCOPE, BACKEND_NOTE),
    "frontend": Profile(FRONTEND_RULES, (), FRONTEND_SCOPE, FRONTEND_NOTE),
}


def canonical_profile(name: str) -> str:
    return "backend" if name == "python-backend" else name


def render_preflight(profile: Profile) -> str:
    questions = ["Assumptions and uncertainties", *(RULES[name].preflight for name in profile.rules)]
    return "\n".join(f"{index}. {text}" for index, text in enumerate(questions, start=1))
