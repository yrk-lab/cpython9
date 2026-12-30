#!/bin/sh
# Make the source bundle, which builds python on 9front with mk alone:
#
#	plan9/source.sh outdir
#
# outdir/python-RELEASE-src.tgz has what the build reads of the commit
# checked out here.  The same commit gives the same file.
set -e
out=$(cd "$1" && pwd)
cd "$(dirname "$0")/.."
release=$(cat plan9/release)
dir=python-$release
git archive --format=tar --prefix="$dir/" HEAD -- LICENSE README.rst \
	Include Lib Modules Objects Parser Programs Python Tools/freeze/flag.py \
	plan9 | gzip -9n >"$out/$dir-src.tgz"
ls -l "$out/$dir-src.tgz"
