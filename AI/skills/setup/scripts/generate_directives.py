#!/usr/bin/env python3
"""Generate and validate all 8 multi-AI directive files from a single canonical template.

This module renders GEMINI.md, CLAUDE.md, AGENTS.md, DEEPSEEK.md,
.github/copilot-instructions.md, .cursor/rules/nievo-rules.mdc,
.windsurf/rules/nievo-rules.md, and .clinerules/nievo-rules.md from
AI/skills/setup/templates/directive.template.md, preventing drift across providers
while preserving optional project-specific rules placed below a custom marker.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import sys
from typing import Sequence

CUSTOM_RULES_MARKER = "<!-- CUSTOM_PROJECT_RULES -->"

BASE_FILES = (
    "AI/Start-here.md",
    "AI/Default.md",
    "AI/Rules.md",
)

STANDARD_FOLLOW_INTRO = (
    "Em toda inicialização e execução neste projeto, o agente DEVE seguir e "
    "considerar ativas as regras e instruções dos seguintes arquivos essenciais:"
)

STANDARD_READ_INTRO = (
    "Em toda inicialização e execução neste projeto, o agente DEVE ler "
    "obrigatoriamente e considerar ativas as regras e instruções dos seguintes "
    "arquivos essenciais:"
)


@dataclass(frozen=True)
class DirectiveTarget:
    """Configuration for a single AI provider directive file."""

    relative_path: str
    title: str
    intro: str
    base_heading: str
    include_style: str
    rel_prefix: str
    lookup_dirs: str
    frontmatter: str = ""


DIRECTIVE_TARGETS: tuple[DirectiveTarget, ...] = (
    DirectiveTarget(
        relative_path="GEMINI.md",
        title="Diretrizes Obrigatórias do Projeto",
        intro=STANDARD_FOLLOW_INTRO,
        base_heading="Arquivos Base e Regras Globais",
        include_style="gemini",
        rel_prefix="",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.agents/`, `.gemini/`",
    ),
    DirectiveTarget(
        relative_path="CLAUDE.md",
        title="Diretrizes Obrigatórias do Projeto",
        intro=STANDARD_FOLLOW_INTRO,
        base_heading="Arquivos Base e Regras Globais",
        include_style="claude",
        rel_prefix="",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.claude/skills/`, `.claude/agents/`, `.agents/`",
    ),
    DirectiveTarget(
        relative_path="AGENTS.md",
        title="Diretrizes Obrigatórias do Projeto",
        intro=(
            "Em toda inicialização e execução neste projeto (OpenAI Codex CLI, "
            "DeepSeek via OpenCode/Cline/Roo Code, Cursor, GitHub Copilot, Windsurf, "
            "Gemini e demais agentes compatíveis com `AGENTS.md`), o agente DEVE ler "
            "obrigatoriamente e considerar ativas as regras e instruções dos "
            "seguintes arquivos essenciais:"
        ),
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.agents/`",
    ),
    DirectiveTarget(
        relative_path="DEEPSEEK.md",
        title="Diretrizes Obrigatórias do Projeto (DeepSeek)",
        intro=(
            "Em toda inicialização e execução neste projeto com DeepSeek CLI ou "
            "agentes compatíveis (OpenCode, Roo Code, Cline), o agente DEVE ler "
            "obrigatoriamente e considerar ativas as regras e instruções dos "
            "seguintes arquivos essenciais:"
        ),
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.opencode/`, `.roo/`, `.cline/`, `.agents/`",
    ),
    DirectiveTarget(
        relative_path=".github/copilot-instructions.md",
        title="Diretrizes Obrigatórias do Projeto (GitHub Copilot)",
        intro=STANDARD_READ_INTRO,
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="../",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.github/skills/`, `.github/agents/`, `.agents/`",
    ),
    DirectiveTarget(
        relative_path=".cursor/rules/nievo-rules.mdc",
        title="Diretrizes Obrigatórias do Projeto (Cursor)",
        intro=STANDARD_READ_INTRO,
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="../../",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.cursor/skills/`, `.cursor/agents/`, `.agents/`",
        frontmatter=(
            "---\n"
            'description: "Diretrizes obrigatórias do projeto NIEVO-AI '
            '(regras globais, fluxo padrão, skills, agents e manifestos)."\n'
            "alwaysApply: true\n"
            "---\n\n"
        ),
    ),
    DirectiveTarget(
        relative_path=".windsurf/rules/nievo-rules.md",
        title="Diretrizes Obrigatórias do Projeto (Windsurf)",
        intro=STANDARD_READ_INTRO,
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="../../",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.windsurf/skills/`, `.agents/`",
        frontmatter="---\ntrigger: always_on\n---\n\n",
    ),
    DirectiveTarget(
        relative_path=".clinerules/nievo-rules.md",
        title="Diretrizes Obrigatórias do Projeto (Cline / DeepSeek IDE)",
        intro=STANDARD_READ_INTRO,
        base_heading="Arquivos Base e Regras Globais (Leitura Obrigatória)",
        include_style="markdown_list",
        rel_prefix="../",
        lookup_dirs="`AI/skills/`, `AI/agents/`, `.cline/skills/`, `.agents/`",
    ),
)


def default_template_path() -> Path:
    """Return the canonical directive.template.md path adjacent to this script."""
    return Path(__file__).resolve().parent.parent / "templates" / "directive.template.md"


def resolve_mode(root: Path, mode: str) -> str:
    """Resolve 'auto' into 'consumer' when Nievo-AI submodule exists, otherwise 'self'."""
    if mode in ("self", "consumer"):
        return mode
    if mode != "auto":
        raise ValueError(f"Unsupported mode: {mode}")
    if (root / "Nievo-AI").exists():
        return "consumer"
    return "self"


def format_base_files(include_style: str, rel_prefix: str) -> str:
    """Format the base rule file imports for the target AI provider."""
    if include_style == "gemini":
        return "\n\n".join(f"@[{path}]({rel_prefix}{path})" for path in BASE_FILES)
    if include_style == "claude":
        return "\n".join(f"@{rel_prefix}{path}" for path in BASE_FILES)
    if include_style == "markdown_list":
        return "\n".join(f"- [{path}]({rel_prefix}{path})" for path in BASE_FILES)
    raise ValueError(f"Unsupported include_style: {include_style}")


def render_directive(template_text: str, target: DirectiveTarget, resolved_mode: str) -> str:
    """Render a single directive file from the canonical template and provider metadata."""
    manifest_dir = "Nievo-AI/manifest" if resolved_mode == "consumer" else "manifest"
    replacements = {
        "[[FRONTMATTER]]": target.frontmatter,
        "[[TITLE]]": target.title,
        "[[INTRO]]": target.intro,
        "[[BASE_HEADING]]": target.base_heading,
        "[[BASE_FILES]]": format_base_files(target.include_style, target.rel_prefix),
        "[[REL]]": target.rel_prefix,
        "[[LOOKUP_DIRS]]": target.lookup_dirs,
        "[[MANIFEST_DIR]]": manifest_dir,
    }
    rendered = template_text
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    if not rendered.endswith("\n"):
        rendered += "\n"
    return rendered


def extract_custom_tail(existing_text: str) -> str:
    """Extract custom project rules from CUSTOM_RULES_MARKER to the end of an existing file."""
    marker_index = existing_text.find(CUSTOM_RULES_MARKER)
    if marker_index == -1:
        return ""
    return "\n" + existing_text[marker_index:].lstrip("\n")


def merge_with_custom_tail(rendered_base: str, existing_text: str | None) -> str:
    """Combine the rendered canonical directive with any preserved custom project rules."""
    if not existing_text:
        return rendered_base
    custom_tail = extract_custom_tail(existing_text)
    if not custom_tail:
        return rendered_base
    return rendered_base.rstrip("\n") + "\n" + custom_tail


def sync_directives(
    root: Path,
    mode: str = "auto",
    check_only: bool = False,
    template_path: Path | None = None,
) -> list[str]:
    """Generate or verify all 8 directive files under root and return drifted/updated paths."""
    if not root.is_dir():
        raise FileNotFoundError(f"Target root directory does not exist: {root}")

    active_template = template_path or default_template_path()
    if not active_template.is_file():
        raise FileNotFoundError(f"Directive template not found: {active_template}")

    template_text = active_template.read_text(encoding="utf-8")
    resolved_mode = resolve_mode(root, mode)
    changed_files: list[str] = []

    for target in DIRECTIVE_TARGETS:
        destination = root / target.relative_path
        existing_text = (
            destination.read_text(encoding="utf-8") if destination.is_file() else None
        )
        rendered_base = render_directive(template_text, target, resolved_mode)
        expected_text = merge_with_custom_tail(rendered_base, existing_text)

        if existing_text != expected_text:
            changed_files.append(target.relative_path)
            if not check_only:
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_text(expected_text, encoding="utf-8", newline="\n")

    return changed_files


def build_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for generating or checking multi-AI directives."""
    parser = argparse.ArgumentParser(
        description="Generate or verify all 8 NIEVO multi-AI directive files from a single template."
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Target repository root directory (default: current working directory).",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "self", "consumer"),
        default="auto",
        help="Manifest path mode: 'self' (manifest/), 'consumer' (Nievo-AI/manifest/), or 'auto'.",
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=None,
        help="Optional override path to directive.template.md.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify that all 8 directive files are synchronized without modifying files.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the directive generator CLI and return the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        changed = sync_directives(
            root=args.root.resolve(),
            mode=args.mode,
            check_only=args.check,
            template_path=args.template.resolve() if args.template else None,
        )
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.check:
        if changed:
            print(
                "Out-of-sync or missing multi-AI directive files:\n- "
                + "\n- ".join(changed),
                file=sys.stderr,
            )
            return 1
        print("All 8 multi-AI directive files are synchronized.")
        return 0

    if changed:
        print("Updated multi-AI directive files:\n- " + "\n- ".join(changed))
    else:
        print("All 8 multi-AI directive files are already up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
