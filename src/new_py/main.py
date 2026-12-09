"""
Author : Ken Youens-Clark <kyclark@gmail.com>
Purpose: Python program to write a Python program
"""

import argparse
import os
import socket
import sys
from datetime import date
from pathlib import Path
from string import Template
from typing import NamedTuple, Optional, TextIO


class Args(NamedTuple):
    """Command-line arguments"""

    program: Path
    name: str
    email: str
    purpose: str
    overwrite: bool
    write_test: bool


# --------------------------------------------------
def get_args() -> Args:
    """Get arguments"""

    parser = argparse.ArgumentParser(
        prog="new.py",
        description="Create Python argparse program",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )

    rc_file = Path.home() / ".new.py"
    defaults = {}
    if rc_file.is_file():
        with open(rc_file, encoding="utf-8") as file_handle:
            defaults = get_defaults(file_handle)

    username = os.getenv("USER") or os.getenv("USERNAME") or "Anonymous"
    hostname = socket.gethostname() or "localhost"

    parser.add_argument("program", help="Program name", type=str)

    parser.add_argument(
        "-n",
        "--name",
        type=str,
        default=defaults.get("name", username),
        help="Name for docstring",
    )

    parser.add_argument(
        "-e",
        "--email",
        type=str,
        default=defaults.get("email", f"{username}@{hostname}"),
        help="Email for docstring",
    )

    parser.add_argument(
        "-p",
        "--purpose",
        type=str,
        default=defaults.get("purpose", "Rock the Casbah"),
        help="Purpose for docstring",
    )

    parser.add_argument(
        "-t", "--write_test", help="Create basic test.py", action="store_true"
    )

    parser.add_argument(
        "-f", "--force", help="Overwrite existing", action="store_true"
    )

    args = parser.parse_args()

    program = Path(args.program.strip())
    if not program.name or program.is_dir():
        parser.error(f'Not a usable filename "{args.program}"')

    # Hyphens are not allowed in module names, so the tests could not
    # import the program. Change only the file name, not its directory.
    program = program.with_name(program.name.replace("-", "_"))

    return Args(
        program=program,
        name=args.name,
        email=args.email,
        purpose=args.purpose,
        overwrite=args.force,
        write_test=args.write_test,
    )


# --------------------------------------------------
def main() -> None:
    """Make a jazz noise here"""

    args = get_args()
    program = args.program

    if program.is_file() and not args.overwrite:
        try:
            answer = input(f'"{program}" exists.  Overwrite? [yN] ')
        except EOFError:
            answer = ""
        if not answer.lower().startswith("y"):
            sys.exit("Will not overwrite. Bye!")

    program.write_text(body(args), encoding="utf-8")
    program.chmod(program.stat().st_mode | 0o111)

    if args.write_test:
        test_dir = Path("tests")
        test_dir.mkdir(exist_ok=True)

        test_file = test_dir / f"{program.stem}_test.py"
        if test_file.is_file():
            print(f'Will not overwrite "{test_file}"!')
        else:
            test_file.write_text(text_test(program), encoding="utf-8")

        makefile = Path("Makefile")
        if makefile.is_file():
            print(f'Will not overwrite "{makefile}"!')
        else:
            makefile.write_text(MAKEFILE, encoding="utf-8")

    print(f'Done, see new script "{program}".')


# --------------------------------------------------
def docstring_safe(value: str) -> str:
    """Make a value safe to put inside a triple-quoted docstring"""

    return (
        value.replace("\\", "\\\\")
        .replace('"""', '\\"\\"\\"')
        .replace("\n", " ")
    )


# --------------------------------------------------
def body(args: Args) -> str:
    """The program template"""

    author = docstring_safe(args.name)
    if args.email:
        author += f" <{docstring_safe(args.email)}>"

    return PROGRAM.substitute(
        author=author,
        date=date.today(),
        purpose=docstring_safe(args.purpose),
        # repr() writes a correctly quoted and escaped string literal
        description=repr(args.purpose),
    )


# --------------------------------------------------
def text_test(program: Path) -> str:
    """Template for test.py"""

    path = program.as_posix()
    if not program.is_absolute():
        path = f"./{path}"

    return TEST.substitute(program=repr(path))


# --------------------------------------------------
def get_defaults(file_handle: Optional[TextIO]) -> dict[str, str]:
    """Get defaults from ~/.new.py: "key=value" lines, "#" for comments"""

    defaults = {}
    if file_handle:
        for line in file_handle:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, val = map(str.strip, line.split("=", 1))
            if key and val:
                defaults[key] = val

    return defaults


# The templates use string.Template ($name placeholders) so that the
# braces in the generated code need no escaping.
PROGRAM = Template('''\
#!/usr/bin/env python3
"""
Author : $author
Date   : $date
Purpose: $purpose
"""

import argparse
from pathlib import Path
from typing import NamedTuple, Optional


class Args(NamedTuple):
    """ Command-line arguments """
    positional: str
    string_arg: str
    int_arg: int
    file: Optional[Path]
    on: bool


# --------------------------------------------------
def get_args() -> Args:
    """ Get command-line arguments """

    parser = argparse.ArgumentParser(
        description=$description,
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)

    parser.add_argument("positional",
                        metavar="str",
                        help="A positional argument")

    parser.add_argument("-s",
                        "--str",
                        help="A named string argument",
                        metavar="str",
                        type=str,
                        default="")

    parser.add_argument("-i",
                        "--int",
                        help="A named integer argument",
                        metavar="int",
                        type=int,
                        default=0)

    parser.add_argument("-f",
                        "--file",
                        help="A readable file",
                        metavar="FILE",
                        type=Path,
                        default=None)

    parser.add_argument("-o",
                        "--on",
                        help="A boolean flag",
                        action="store_true")

    args = parser.parse_args()

    if args.file and not args.file.is_file():
        parser.error(f'No such file: "{args.file}"')

    return Args(positional=args.positional,
                string_arg=args.str,
                int_arg=args.int,
                file=args.file,
                on=args.on)


# --------------------------------------------------
def main() -> None:
    """ Make a jazz noise here """

    args = get_args()
    str_arg = args.string_arg
    int_arg = args.int_arg
    file_arg = args.file
    flag_arg = args.on
    pos_arg = args.positional

    print(f'str_arg = "{str_arg}"')
    print(f'int_arg = "{int_arg}"')
    print(f'file_arg = "{file_arg or ""}"')
    print(f'flag_arg = "{flag_arg}"')
    print(f'positional = "{pos_arg}"')

    if file_arg:
        with open(file_arg, encoding="utf-8") as file_handle:
            for line in file_handle:
                print(line, end="")


# --------------------------------------------------
if __name__ == "__main__":
    main()
''')

TEST = Template('''\
""" Tests """

import os
from subprocess import getstatusoutput

PRG = $program


# --------------------------------------------------
def test_exists():
    """ Program exists """

    assert os.path.isfile(PRG)


# --------------------------------------------------
def test_usage():
    """ Usage """

    for flag in ["-h", "--help"]:
        retval, out = getstatusoutput(f"{PRG} {flag}")
        assert retval == 0
        assert out.lower().startswith("usage")


# --------------------------------------------------
def test_ok():
    """ OK """

    retval, out = getstatusoutput(f"{PRG} foo")
    assert retval == 0
    assert out.splitlines()[-1] == 'positional = "foo"'
''')

MAKEFILE = """\
.PHONY: test

test:
\tpython3 -m pytest -xv --flake8 --pylint
"""


# --------------------------------------------------
if __name__ == "__main__":
    main()
