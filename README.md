# new.py

Python program to write new Python programs

## Description

The "new.py" program is intended to automate the creation of a program that uses argparse to handle command-line arguments.
Run with `-h|--help` for the documentation:

```
usage: new.py [-h] [-n NAME] [-e EMAIL] [-p PURPOSE] [-t] [-f] program

Create Python argparse program

positional arguments:
  program               Program name

options:
  -h, --help            show this help message and exit
  -n, --name NAME       Name for docstring (default: kyclark)
  -e, --email EMAIL     Email for docstring (default: kyclark@localhost)
  -p, --purpose PURPOSE
                        Purpose for docstring (default: Rock the Casbah)
  -t, --write_test      Create basic test.py (default: False)
  -f, --force           Overwrite existing (default: False)
```

The only required argument is the "program" name:

```
$ new.py foo.py
Done, see new script "foo.py".
```

Any hyphens in the file name are changed to underscores (e.g., `my-prog.py` becomes `my_prog.py`) so that the program can be imported by its tests.

Now you will have a program that will accept the following parameters:

```
$ ./foo.py -h
usage: foo.py [-h] [-s str] [-i int] [-f FILE] [-o] str

Rock the Casbah

positional arguments:
  str              A positional argument

options:
  -h, --help       show this help message and exit
  -s, --str str    A named string argument (default: )
  -i, --int int    A named integer argument (default: 0)
  -f, --file FILE  A readable file (default: None)
  -o, --on         A boolean flag (default: False)
```

Edit the "get_args()" function to whatever your program's requirements may be.

If you run this same command again, the "foo.py" file will be detected, and you will be prompted to see if you wish to overwrite it.
Unless you answer "yes," the program will exit:

```
$ new.py foo.py
"foo.py" exists.  Overwrite? [yN] n
Will not overwrite. Bye!
```

If you do wish to overwrite the program, you can use the `-f|--force` flag:

```
$ new.py foo.py -f
Done, see new script "foo.py".
```

By default, the name is your username and the email is your username at your computer's hostname.
You can indicate the name and email address you wish to appear in the
program's docstrings, or you can write a _~/.new.py_ configuration file
with these parameters, e.g.:

```
$ cat ~/.new.py
# Lines starting with "#" are ignored
name=Ken Youens-Clark
email=kyclark@gmail.com
purpose=Look out, you rock-and-rollers!
```

The `-p|--purpose` option will also become part of the program docstring/argparse documentation.
You can also add a "purpose" option to your "~/.new.py" file to override the default "Rock the Casbah" value.

Use the `-t|--write_test` option to also create a "tests/{prg}_test.py" file and a "Makefile".
Neither is overwritten if it already exists, even with `--force`:

```
$ new.py -t foo.py
Done, see new script "foo.py".
```

Now you should have the following files:

```
$ find . -type f
./Makefile
./tests/foo_test.py
./foo.py
```

You can run "make test" to execute "python3 -m pytest -xv --flake8 --pylint".
This needs the `pytest`, `pytest-flake8`, and `pytest-pylint` packages; without the plugins, run "python3 -m pytest -xv" instead:

```
$ python3 -m pytest -xv
============================= test session starts ==============================
...

tests/foo_test.py::test_exists PASSED                                    [ 33%]
tests/foo_test.py::test_usage PASSED                                     [ 66%]
tests/foo_test.py::test_ok PASSED                                        [100%]

============================== 3 passed in 0.12s ===============================
```

## Installation

Install from PyPI with [uv](https://docs.astral.sh/uv/) (or `pipx install new-py`):

```
$ uv tool install new-py
```

This puts the `new.py` command into `~/.local/bin`, which should be in your `$PATH`.

## Development

The tests and linters run with uv:

```
$ make test     # uv run pytest -xv
$ make lint     # flake8 and pylint
$ make install  # install this checkout as the new.py command
```

GitHub Actions runs the same tests and linters on every push and pull request.
See [RELEASING.md](RELEASING.md) for how to publish a new version to PyPI.

## Author

Ken Youens-Clark <kyclark@gmail.com>
