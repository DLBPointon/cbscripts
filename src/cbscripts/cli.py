import logging
import os
import sys
from dataclasses import dataclass
from pathlib import Path

import typer
import yaml
from rich.logging import RichHandler

from cbscripts.rehash_scanners import main as rehash_scanners
from cbscripts.scan_dir import main as scan_dir
from cbscripts.sort_cb import main as sort_comics

app = typer.Typer()

## SOME SET UP FOR CUSTOM LOG LEVELS
MORE_INFO = logging.INFO - 5
logging.addLevelName(MORE_INFO, "MORE_INFO")


def more_info(self, message, *args, **kwargs):
    if self.isEnabledFor(MORE_INFO):
        self._log(MORE_INFO, message, args, **kwargs)


# ignore
logging.Logger.more_info = more_info


@dataclass
class ConfigData:
    database_file: Path
    rename_format: str = "N"
    log_level: str = "INFO"
    publisher_mapping_file: Path | None = None
    scanner_db: Path | None = None
    delimiter: str | None = None
    hash_threads: int = 2

    def __post_init__(self):
        self.hash_threads = max(1, min(self.hash_threads, 12))


def setup_logging(log_level: str):
    level_mapping = {
        "DEBUG": logging.DEBUG,
        "MORE_INFO": MORE_INFO,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }

    if log_level.upper() not in level_mapping:
        raise ValueError(f"Invalid log level: {log_level}\nSelect from {level_mapping.keys()}")

    logging.basicConfig(
        level=level_mapping[log_level.upper()],
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler("ComicBookScripts.log"),  # logs to file
            RichHandler(rich_tracebacks=True),  # logs to console
        ],
    )

    # Completely suppress SQLAlchemy engine logging
    sqlalchemy_engine = logging.getLogger("sqlalchemy.engine")
    sqlalchemy_engine.setLevel(logging.CRITICAL + 1)  # Above CRITICAL = no output
    sqlalchemy_engine.handlers = []  # Remove all handlers
    sqlalchemy_engine.addHandler(logging.NullHandler())  # Add null handler

    return logging.getLogger("ComicBookScripts")


def load_config(config_file: str) -> ConfigData:
    config_file = os.path.expanduser(config_file)
    if not os.path.exists(config_file):
        sys.exit(f"Config file not found: {config_file}, please create it!")
    with open(config_file, "r") as f:
        data = yaml.safe_load(f)
        return ConfigData(**data)


@app.callback()
def get_config(
    context: typer.Context,
    config_file: str = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to Global config file",
        show_default=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        writable=False,
    ),
    log_level: str = typer.Option("INFO", "--log-level", "-l", help="Log level", show_default=True),
):
    config_file = config_file if config_file else "~/.config/cbscripts/.cbscript.config"

    config_data = load_config(config_file)
    if not config_data.log_level and log_level:
        config_data.log_level = log_level

    setup_logging(log_level)

    context.obj = config_data


@app.command()
def scan(
    context: typer.Context,
    directory: str,
    scan_subs: bool = False,
    output_directory: str = "cb_sorted/",
    update_database: bool = True,
    hash_pages: bool = True,
    scanner_db: str | None = None,
    publisher_mapping_file: str | None = None,
    hash_threads: int | None = None,
):
    """
    Scan a given directory of comic books (in CBZ format) and insert them into a SQLite database.
    """
    scan_dir(
        context,
        directory,
        scan_subs,
        update_database,
        hash_pages,
        scanner_db,
        publisher_mapping_file,
        hash_threads,
    )


@app.command()
def sort(
    context: typer.Context,
    directory: str,
    dry_run: bool = False,
    scan_subs: bool = False,
    rename_files: bool = False,
    output_directory: str = "cb_sorted/",
):
    """
    Rename comics in a given directory.
    """
    sort_comics(context, directory, dry_run, scan_subs, output_directory)


@app.command()
def rehash(
    context: typer.Context,
    scanner_directory: Path,
    terminal: bool = False,
    replace_default: bool = False,
):
    """
    Rehash the scanner files in the given directory and output the results to the specified file.
    """
    rehash_scanners(context, scanner_directory, terminal, replace_default)


if __name__ == "__main__":
    app()
