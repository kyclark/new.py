"""Tests for new.py"""

import io
import os
import random
import string
import subprocess
import sys
from pathlib import Path

import pytest

from new_py import Args, body, get_defaults, text_test


# --------------------------------------------------
def run(args, cwd: Path, stdin: str = "") -> subprocess.CompletedProcess:
    """Run a command in cwd with HOME there too, so ~/.new.py is ignored"""

    env = {**os.environ, "HOME": str(cwd), "USERPROFILE": str(cwd)}
    return subprocess.run(
        args,
        cwd=cwd,
        env=env,
        input=stdin,
        capture_output=True,
        text=True,
        check=False,
    )


# --------------------------------------------------
def new_py(args, cwd: Path, stdin: str = "") -> subprocess.CompletedProcess:
    """Run new.py"""

    return run([sys.executable, "-m", "new_py.main", *args], cwd, stdin)


# --------------------------------------------------
def random_string() -> str:
    """Generate a random string"""

    k = random.randint(5, 10)
    return "".join(random.choices(string.ascii_letters + string.digits, k=k))


# --------------------------------------------------
def make_args(**kwargs) -> Args:
    """Args with defaults for body()"""

    values = {
        "program": Path("foo.py"),
        "name": "Name",
        "email": "me@example.com",
        "purpose": "Purpose",
        "overwrite": False,
        "write_test": False,
    }
    values.update(kwargs)
    return Args(**values)


# --------------------------------------------------
def test_get_defaults() -> None:
    """Test get_defaults()"""

    expected = {
        random_string(): random_string() for _ in range(random.randint(3, 7))
    }
    text = io.StringIO("\n".join(f"{k}={v}" for k, v in expected.items()))
    assert get_defaults(text) == expected
    assert not get_defaults(None)


# --------------------------------------------------
def test_get_defaults_comments_and_equals() -> None:
    """Comments and blank lines are skipped; values may contain "=" """

    text = io.StringIO(
        "# name=Commented Out\n\nname = Ken\npurpose=a=b\nnovalue=\njunk\n"
    )
    assert get_defaults(text) == {"name": "Ken", "purpose": "a=b"}


# --------------------------------------------------
def test_text_test_paths() -> None:
    """The generated test runs the program by a usable path"""

    assert "PRG = './foo.py'" in text_test(Path("foo.py"))
    assert "PRG = './bin/foo.py'" in text_test(Path("bin/foo.py"))
    assert "PRG = '/tmp/foo.py'" in text_test(Path("/tmp/foo.py"))


# --------------------------------------------------
@pytest.mark.parametrize(
    "text",
    [
        "Ken's \"tool\"",
        'Ends with a quote"',
        'Has """triple""" quotes',
        "Back\\slash",
        "Two\nlines",
    ],
)
def test_body_quotes(text: str) -> None:
    """Quotes and backslashes in the docstring values still compile"""

    code = body(make_args(name=text, email=text, purpose=text))
    compile(code, "generated.py", "exec")


# --------------------------------------------------
def test_usage(tmp_path: Path) -> None:
    """Prints usage"""

    for flag in ["-h", "--help"]:
        result = new_py([flag], tmp_path)
        assert result.returncode == 0
        assert result.stdout.lower().startswith("usage")


# --------------------------------------------------
def test_bad_program_name(tmp_path: Path) -> None:
    """A blank name or a directory is rejected"""

    for name in [" ", "."]:
        result = new_py([name], tmp_path)
        assert result.returncode == 2
        assert "Not a usable filename" in result.stderr


# --------------------------------------------------
def test_ok(tmp_path: Path) -> None:
    """Writes a program, a test and a Makefile that all work"""

    result = new_py(["-t", "-p", "Ken's \"tool\"", "my-prog.py"], tmp_path)
    assert result.returncode == 0
    assert result.stdout == 'Done, see new script "my_prog.py".\n'

    program = tmp_path / "my_prog.py"
    assert program.is_file()
    assert os.access(program, os.X_OK)
    assert (tmp_path / "tests" / "my_prog_test.py").is_file()
    assert (tmp_path / "Makefile").is_file()

    # Help shows the purpose, quotes and all
    usage = run([sys.executable, str(program), "--help"], tmp_path)
    assert usage.returncode == 0
    assert usage.stdout.lower().startswith("usage:")
    assert "Ken's \"tool\"" in usage.stdout

    # Runs with only the positional argument
    out = run([sys.executable, str(program), "bar"], tmp_path)
    assert out.returncode == 0
    assert out.stdout.splitlines()[-1] == 'positional = "bar"'

    # Prints a given file, and rejects a missing one
    (tmp_path / "input.txt").write_text("hello\n", encoding="utf-8")
    out = run([sys.executable, str(program), "-f", "input.txt", "x"], tmp_path)
    assert out.returncode == 0
    assert 'file_arg = "input.txt"' in out.stdout
    assert out.stdout.endswith("hello\n")

    out = run(
        [sys.executable, str(program), "-f", "missing.txt", "x"], tmp_path
    )
    assert out.returncode == 2
    assert 'No such file: "missing.txt"' in out.stderr

    # The generated tests pass
    tests = run([sys.executable, "-m", "pytest", "-q", "tests"], tmp_path)
    assert tests.returncode == 0, tests.stdout


# --------------------------------------------------
def test_overwrite(tmp_path: Path) -> None:
    """An existing file is kept unless the user agrees or uses --force"""

    program = tmp_path / "foo.py"
    program.write_text("original\n", encoding="utf-8")

    # No input at all (e.g., not a terminal) means no
    result = new_py(["foo.py"], tmp_path)
    assert result.returncode == 1
    assert "Will not overwrite" in result.stderr
    assert program.read_text(encoding="utf-8") == "original\n"

    result = new_py(["foo.py"], tmp_path, stdin="n\n")
    assert result.returncode == 1
    assert program.read_text(encoding="utf-8") == "original\n"

    result = new_py(["foo.py"], tmp_path, stdin="y\n")
    assert result.returncode == 0
    assert program.read_text(encoding="utf-8") != "original\n"

    program.write_text("original\n", encoding="utf-8")
    result = new_py(["--force", "foo.py"], tmp_path)
    assert result.returncode == 0
    assert program.read_text(encoding="utf-8") != "original\n"


# --------------------------------------------------
def test_keeps_existing_test_and_makefile(tmp_path: Path) -> None:
    """-t never overwrites an existing test file or Makefile"""

    (tmp_path / "tests").mkdir()
    test_file = tmp_path / "tests" / "foo_test.py"
    test_file.write_text("mine\n", encoding="utf-8")
    makefile = tmp_path / "Makefile"
    makefile.write_text("mine\n", encoding="utf-8")

    result = new_py(["-t", "foo.py"], tmp_path)
    assert result.returncode == 0
    assert "Will not overwrite" in result.stdout
    assert test_file.read_text(encoding="utf-8") == "mine\n"
    assert makefile.read_text(encoding="utf-8") == "mine\n"
