# CPython on Plan 9

The branch plan9 builds CPython for 9front amd64 with clang's kencc mode
(the llvm-project fork, branch plan9) over cxx9, the C library that
gives ISO C and POSIX over Plan 9's own libc.  The objects are .6
files and 6l links them with the system's libraries, so python is an
ordinary Plan 9 binary.  There are no shared libraries: every module
written in C is built into it.

## Files

What the port chooses, kept by hand:

    plan9/setup         configure's answers for Makefile.pre.in, and
                        the modules left out, each with why
    plan9/defines       configure's answers for pyconfig.h: what Plan 9
                        (cxx9) has
    plan9/release       the release: CPython's version and a count
    plan9/mkfile        the build on 9front
    plan9/Makefile      the cross build on Linux
    plan9/pack.sh       the package, for 9front's catalogue (dist(1))
    plan9/source.sh     the source bundle, which builds with mk alone
    plan9/test          the core batch of tests and its scoring

What plan9/gen.py makes from those and CPython's own build files
(Makefile.pre.in, Modules/Setup*.in, Modules/config.c.in,
pyconfig.h.in, Tools/build/freeze_modules.py):

    plan9/files         the version and the C files: the interpreter,
                        its modules (with the test suite's), and those
                        that differ between python and _freeze_module
    plan9/frozen        the modules python starts with, frozen into it
    plan9/config.c      the table of built-in modules
    plan9/pyconfig.h    the configuration
    plan9/_sysconfigdata__plan9_.py
                        sysconfig's build variables

They are committed, so that a build needs no python; CI fails when they
are not what gen.py makes.

## Building

On 9front, with the clang package installed, from the top of the
source:

    mk -f plan9/mkfile
    mk -f plan9/mkfile install

python goes to /amd64/bin and its library, Lib in this tree, to
/sys/lib/python3.15.  PYTHONHOME can name another place, which has
lib/python3.15 below it.  ROOT=dir installs below dir instead.

On Linux, with the fork's clang, a 9front root that has the clang
package's headers and libraries, and a 6l for Linux:

    make -f plan9/Makefile T=clang's/bin R=9front-root L6=6l \
        F=Programs/_freeze_module B=builddir

F is the _freeze_module of a Linux build of the same source.  The
target builddir/link compiles without linking and lists the objects
for c++l on 9front, as CI does.

## Tests

A testcase that passes on Linux has to pass on Plan 9, unless
plan9/test/skip says why it can't.  Both run the same Lib/test, one
process for each test file on Plan 9:

    python -m test --junit-xml linux.xml `cat plan9/test/coretests`
    plan9/test/core.rc python-RELEASE-9front-amd64.tgz outdir
    python3 plan9/test/score.py linux.xml outdir plan9/test/skip

## CI

.github/workflows/plan9.yml builds python twice, cross on Linux by
clang's last release and on 9front from the source bundle by the clang
in p9vm's image, and runs the core batch with each package.  Both
build in /tmp/python-RELEASE, as the objects name their sources' full
paths: the same compiler makes the same package, and a note on the
run says whether it did.  On the branch plan9, a new release in
plan9/release is published with the native package, the source bundle
and the lines for its catalogue entry.

## Keeping up with CPython

The branches:

    main    CPython's releases, one commit each, the tree of its tag
            without its history
    plan9   main with the port: what CPython could take, then plan9/
            and .github/workflows/plan9.yml

A new release goes on main as a commit whose parent is the last one,
so that git can merge it into plan9.  For 3.15.4:

    git fetch origin main
    git fetch --depth 1 https://github.com/python/cpython tag v3.15.4
    c=`git commit-tree 'v3.15.4^{tree}' -p origin/main -m 'CPython 3.15.4'`
    git push origin $c:main

Then, on a branch off plan9 and as a pull request into it:

    git merge main

and make the lists again:

    python3 plan9/gen.py
    git diff plan9

gen.py says what is new and what is gone, and the diff shows the rest:

- a new module is built in; if it can't be, plan9/setup leaves it out
  and says why
- a name gone from pyconfig.h.in is to go from plan9/defines
- a new name in pyconfig.h.in stays undefined; if Plan 9 has it, a
  Linux build's pyconfig.h says what to put in plan9/defines
- plan9/release is to name the new version, with -1

Then build both ways, run the core batch against Linux's run of the
same release, and merge when CI passes; the release then publishes
itself.  A new minor version needs nothing more: the version comes
from Include/patchlevel.h.

A change of CPython's own files that the port needs goes on its own
branch off main, as a pull request into main, so that it stays one
that could go to CPython; the port's pull request into plan9 then
merges that branch with the rest.

## Not yet

Threads beyond the basics, sockets, zlib and the other modules over
outside libraries; _ssl over libsec; arm64.
