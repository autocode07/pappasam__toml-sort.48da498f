"""Toml Sort command line interface."""

import argparse
import sys
from argparse import ArgumentParser
from typing import Any, Dict, List, Optional, Type

import tomlkit

from .tomlsort import (
    CommentConfiguration,
    FormattingConfiguration,
    SortConfiguration,
    TomlSort,
)

__all__ = ["cli"]

STD_STREAM = "-"  # The standard stream
ENCODING = "UTF-8"  # Currently, we only support UTF-8


def get_version() -> str:
    """Get the program version."""
    # pylint: disable=import-outside-toplevel
    try:
        # Type checker for Python < 3.8 fails.
        # Since this ony happens here, we just ignore.
        from importlib.metadata import version  # type: ignore
    except ImportError:
        try:
            # Below ignored both because this a redefinition from above, and
            # because importlib_metadata isn't known by mypy. Ignored because
            # this is intentional.
            from importlib_metadata import version  # type: ignore
        except ImportError:
            print(
                "Error: unable to get version. "
                "If using Python < 3.8, you must install "
                "`importlib_metadata` to get the version.",
                file=sys.stderr,
            )
            sys.exit(1)
    return version("toml-sort")


def printerr(arg: str) -> None:
    """Print to stderr."""
    print(arg, file=sys.stderr)


def read_file(path: str) -> str:
    """Read contents from a file."""
    if path == STD_STREAM:
        return sys.stdin.read()
    with open(path, "r", encoding=ENCODING) as fileobj:
        return fileobj.read()


def write_file(path: str, content: str) -> None:
    """Write content to a path."""
    if path == STD_STREAM:
        print(content, end="")
        return
    with open(path, "w", encoding=ENCODING) as fileobj:
        fileobj.write(content)


def validate_and_copy(
    data: Dict[str, Any], target: Dict[str, Any], key: str, type_: Type
) -> None:
    """Validate a configuration key."""
    if key not in data:
        return
    if not isinstance(data[key], type_):
        printerr(f"Value of tool.tomlsort.{key} should be of type {type_}.")
        sys.exit(1)
    target[key] = data.pop(key)


def load_config_file() -> Dict[str, Any]:
    """Load the configuration from pyproject.toml."""
    try:
        with open("pyproject.toml", encoding="utf-8") as file:
            content = file.read()
    except OSError:
        return {}

    document = tomlkit.parse(content)
    tool_section = document.get("tool", tomlkit.document())
    toml_sort_section = tool_section.get("tomlsort", tomlkit.document())
    config = dict(toml_sort_section)

    clean_config: Dict[str, Any] = {}
    validate_and_copy(config, clean_config, "all", bool)
    validate_and_copy(config, clean_config, "in_place", bool)
    validate_and_copy(config, clean_config, "no_header", bool)
    validate_and_copy(config, clean_config, "no_comments", bool)
    validate_and_copy(config, clean_config, "no_header_comments", bool)
    validate_and_copy(config, clean_config, "no_footer_comments", bool)
    validate_and_copy(config, clean_config, "no_inline_comments", bool)
    validate_and_copy(config, clean_config, "no_block_comments", bool)
    validate_and_copy(config, clean_config, "check", bool)
    validate_and_copy(config, clean_config, "ignore_case", bool)
    validate_and_copy(config, clean_config, "no_sort_tables", bool)
    validate_and_copy(config, clean_config, "sort_inline_tables", bool)
    validate_and_copy(config, clean_config, "sort_inline_arrays", bool)
    validate_and_copy(config, clean_config, "sort_table_keys", bool)
    validate_and_copy(
        config, clean_config, "spaces_before_inline_comment", int
    )
    validate_and_copy(config, clean_config, "spaces_indent_inline_array", int)
    validate_and_copy(
        config, clean_config, "trailing_comma_inline_array", bool
    )

    if config:
        printerr(f"Unexpected configuration values: {config}")
        sys.exit(1)

    return clean_config


def get_parser() -> ArgumentParser:
    """Get the argument parser."""
    config = load_config_file()
    
    parser = ArgumentParser(
        description="Toml Sort command line interface."
    )
    
    parser.add_argument(
        "--version",
        action="store_true",
        help="Show version and exit"
    )
    
    parser.add_argument(
        "filenames",
        nargs="*",
        help="TOML files to sort"
    )
    
    parser.add_argument(
        "--output", "-o",
        help="Output file (default: stdout)"
    )
    
    parser.add_argument(
        "--in-place", "-i",
        action="store_true",
        default=config.get("in_place", False),
        help="Sort files in place"
    )
    
    parser.add_argument(
        "--check",
        action="store_true", 
        default=config.get("check", False),
        help="Check if files are sorted"
    )
    
    parser.add_argument(
        "--all", "-a",
        action="store_true",
        default=config.get("all", False),
        help="Sort all keys and arrays"
    )
    
    parser.add_argument(
        "--no-header",
        action="store_true",
        default=config.get("no_header", False),
        help="Remove header comment"
    )
    
    parser.add_argument(
        "--no-comments",
        action="store_true",
        default=config.get("no_comments", False),
        help="Remove all comments"
    )
    
    parser.add_argument(
        "--no-header-comments",
        action="store_true",
        default=config.get("no_header_comments", False),
        help="Remove header comments"
    )
    
    parser.add_argument(
        "--no-footer-comments",
        action="store_true",
        default=config.get("no_footer_comments", False),
        help="Remove footer comments"
    )
    
    parser.add_argument(
        "--no-inline-comments",
        action="store_true",
        default=config.get("no_inline_comments", False),
        help="Remove inline comments"
    )
    
    parser.add_argument(
        "--no-block-comments",
        action="store_true",
        default=config.get("no_block_comments", False),
        help="Remove block comments"
    )
    
    parser.add_argument(
        "--ignore-case",
        action="store_true",
        default=config.get("ignore_case", False),
        help="Ignore case when sorting"
    )
    
    parser.add_argument(
        "--no-sort-tables",
        action="store_true",
        default=config.get("no_sort_tables", False),
        help="Do not sort tables"
    )
    
    parser.add_argument(
        "--sort-table-keys",
        action="store_true",
        default=config.get("sort_table_keys", False),
        help="Sort table keys"
    )
    
    parser.add_argument(
        "--sort-inline-tables",
        action="store_true",
        default=config.get("sort_inline_tables", False),
        help="Sort inline tables"
    )
    
    parser.add_argument(
        "--sort-inline-arrays",
        action="store_true",
        default=config.get("sort_inline_arrays", False),
        help="Sort inline arrays"
    )
    
    parser.add_argument(
        "--spaces-before-inline-comment",
        type=int,
        default=config.get("spaces_before_inline_comment", 2),
        help="Number of spaces before inline comments"
    )
    
    parser.add_argument(
        "--spaces-indent-inline-array",
        type=int,
        default=config.get("spaces_indent_inline_array", 2),
        help="Number of spaces to indent inline arrays"
    )
    
    parser.add_argument(
        "--trailing-comma-inline-array",
        action="store_true",
        default=config.get("trailing_comma_inline_array", False),
        help="Add trailing comma to inline arrays"
    )
    
    return parser


def cli(  # pylint: disable=too-many-branches
    arguments: Optional[List[str]] = None,
) -> None:
    """Toml sort cli implementation."""
    args = get_parser().parse_args(args=arguments)  # strip command itself
    if args.version:
        print(get_version())
        sys.exit(0)

    filenames_clean = args.filenames if args.filenames else (STD_STREAM,)
    usage_errors = []

    if len(filenames_clean) > 1:
        if not (args.in_place or args.check):
            usage_errors.append(
                "'--check' or '--in-place' required if using 2+ FILENAME args"
            )
        if args.output is not None:
            usage_errors.append("'--output' not allowed with 2+ FILENAME args")
    if args.in_place and STD_STREAM in filenames_clean:
        usage_errors.append(
            f"'--in-place' not allowed with stdin FILENAME '{STD_STREAM}'"
        )
    if args.in_place and args.output is not None:
        usage_errors.append(
            "'--output' and '--in-place' cannot be used together"
        )

    if usage_errors:
        printerr("Usage error(s):")
        for errno, usage_error in enumerate(usage_errors):
            printerr(f"{errno + 1}. {usage_error}")
        sys.exit(1)

    output_clean = args.output if args.output is not None else STD_STREAM
    check_failures = []

    for filename in filenames_clean:
        original_toml = read_file(filename)
        sorted_toml = TomlSort(
            input_toml=original_toml,
            comment_config=CommentConfiguration(
                header=not bool(
                    args.no_header
                    or args.no_header_comments
                    or args.no_comments
                ),
                footer=not bool(args.no_footer_comments or args.no_comments),
                block=not bool(args.no_block_comments or args.no_comments),
                inline=not bool(args.no_inline_comments or args.no_comments),
            ),
            sort_config=SortConfiguration(
                ignore_case=args.ignore_case,
                tables=not bool(args.no_sort_tables),
                table_keys=bool(args.sort_table_keys or args.all),
                inline_tables=bool(args.sort_inline_tables or args.all),
                inline_arrays=bool(args.sort_inline_arrays or args.all),
            ),
            format_config=FormattingConfiguration(
                spaces_before_inline_comment=args.spaces_before_inline_comment,
                spaces_indent_inline_array=args.spaces_indent_inline_array,
                trailing_comma_inline_array=args.trailing_comma_inline_array,
            ),
        ).sorted()
        if args.check:
            if original_toml != sorted_toml:
                check_failures.append(filename)
        elif args.in_place:
            write_file(filename, sorted_toml)
        elif len(filenames_clean) == 1:
            write_file(output_clean, sorted_toml)
        else:
            printerr("Uncaught error. Please submit GitHub issue:")
            printerr("<https://github.com/pappasam/toml-sort/issues>")
            sys.exit(1)

    if args.check and check_failures:
        printerr(f"{len(check_failures)} check failure(s):")
        for check_failure in check_failures:
            printerr(f"  - {check_failure}")
        sys.exit(1)
