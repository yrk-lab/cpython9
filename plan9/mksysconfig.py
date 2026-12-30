"""Make plan9/_sysconfigdata__plan9_.py, sysconfig's build variables:
plan9/pyconfig.h's, and where things are.  With any python 3:

    python3 plan9/mksysconfig.py >plan9/_sysconfigdata__plan9_.py
"""
import pprint
import sysconfig

v = sysconfig.parse_config_h(open("plan9/pyconfig.h"))
v.update(VERSION="3.15", prefix="/sys", exec_prefix="/sys", CC="clang",
    CFLAGS="", LDFLAGS="", EXT_SUFFIX=".so", SHLIB_SUFFIX=".so", SOABI="",
    MULTIARCH="", LIBDIR="/sys/lib", Py_ENABLE_SHARED=0, CONFIG_ARGS="",
    HOST_GNU_TYPE="amd64-plan9")
print("# Made by plan9/mksysconfig.py from plan9/pyconfig.h.")
print("build_time_vars = ", end="")
pprint.pprint(v)
