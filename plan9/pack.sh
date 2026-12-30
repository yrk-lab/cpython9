#!/bin/sh
# Make the package from a tree that `mk install` or `make install` put
# python in, for 9front's catalogue (dist(1)):
#
#	plan9/pack.sh root outdir
#
# outdir/python-RELEASE-9front-amd64.tgz has root's amd64/bin/python and
# sys/lib/python3.*.  The same tree and SOURCE_DATE_EPOCH give the same
# file.
set -e
root=$1
release=$(cat "$(dirname "$0")/release")
out=$(cd "$2" && pwd)/python-$release-9front-amd64.tgz
lib=$(cd "$root" && echo sys/lib/python3.*)
tar -C "$root" --sort=name --mtime=@"${SOURCE_DATE_EPOCH:-0}" \
	--owner=sys:3 --group=sys:3 --mode=u=rwX,g=rwX,o=rX --format=ustar \
	-c amd64/bin/python "$lib" | gzip -9n >"$out"
ls -l "$out"
