CPython for 9front amd64, built on 9front by the clang package (kencc
mode, over cxx9).

    python-RELEASE-9front-amd64.tgz  python and its library, for dist(1)
    python-RELEASE-src.tgz           the source that built it, with mk
    source                           the lines for its catalogue entry

python is /amd64/bin/python; its library is /sys/lib/python3.15.  Not
there yet: threads beyond the basics, sockets, _ssl, zlib and the other
modules over outside libraries.  plan9/README.md in the source says
more.
