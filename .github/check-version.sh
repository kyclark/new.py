#!/usr/bin/env bash
# Usage: check-version.sh VERSION
# Fails unless VERSION (a release tag without its "v") matches the
# project version in pyproject.toml. Run from the repository root.
set -euo pipefail

version=${1:?usage: check-version.sh VERSION}
project_version=$(sed -n 's/^version = "\(.*\)"$/\1/p' pyproject.toml | head -n 1)

if [[ "$version" != "$project_version" ]]; then
    echo "::error::Tag v$version does not match pyproject.toml version $project_version"
    exit 1
fi

echo "Version $version is consistent"
