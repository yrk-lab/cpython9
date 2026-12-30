# CPython on Plan 9

The branch plan9 builds CPython for 9front amd64 with clang's kencc mode
(the llvm-project fork, branch plan9) over cxx9, the C library that
gives ISO C and POSIX over Plan 9's own libc.  The objects are .6
files and 6l links them with the system's libraries, so python is an
ordinary Plan 9 binary.  There are no shared libraries: every module
written in C is built into it.

## Files

    plan9/files         the C files: the interpreter, its modules (with
                        the test suite's), and those that differ
                        between python and _freeze_module
    plan9/frozen        the modules python starts with, frozen into it
    plan9/pyconfig.h    the configuration, kept by hand from a Linux
                        build's, with what cxx9 has
    plan9/config.c      the table of built-in modules
    plan9/_sysconfigdata__plan9_.py
                        sysconfig's build variables, made from
                        pyconfig.h by plan9/mksysconfig.py
    plan9/mkfile        the build on 9front
    plan9/Makefile      the cross build on Linux
    plan9/pack.sh       the package, for 9front's catalogue (dist(1))
    plan9/source.sh     the source bundle, which builds with mk alone
    plan9/release       the release: CPython's version and a count
    plan9/test          the core batch of tests and its scoring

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

## Not yet

Threads beyond the basics, sockets, zlib and the other modules over
outside libraries; _ssl over libsec; arm64.
