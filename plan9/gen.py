#!/usr/bin/env python3
"""Make the port's copies of CPython's build lists from CPython's own files.

    python3 plan9/gen.py

reads Makefile.pre.in, Modules/Setup.bootstrap.in, Modules/Setup.stdlib.in,
Modules/config.c.in, pyconfig.h.in and Tools/build/freeze_modules.py, with
the port's answers in plan9/setup and plan9/defines, and writes

    plan9/files       the C files of python and _freeze_module
    plan9/frozen      the modules python starts with
    plan9/config.c    the built-in modules
    plan9/pyconfig.h  what configure would write
    plan9/_sysconfigdata__plan9_.py
                      sysconfig's build variables

It says on standard error what the answers name that CPython no longer
has, which of CPython's modules are new to the port, and when
plan9/release is not for this version of CPython.
"""

import os
import pprint
import re
import sys

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, "Tools/build")


def warn(*args):
    print("gen.py:", *args, file=sys.stderr)


def answers():
    """plan9/setup: configure's @NAME@ values, and the modules left out."""
    subst, out = {}, {}
    for line in open("plan9/setup"):
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith("-"):
            out[line[1:].split()[0]] = True
        else:
            name, value = line.split("=", 1)
            subst[name.strip()] = value.strip()
    return subst, out


def makevars(subst):
    """The variables of Makefile.pre.in, as written."""
    text = open("Makefile.pre.in").read().replace("\\\n", " ")
    var = {}
    for line in text.splitlines():
        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*=(.*)", line)
        if m:
            var[m.group(1)] = m.group(2).split("#", 1)[0].strip()

    def expand(s):
        s = re.sub(r"@(\w+)@", lambda m: expand(subst.get(m.group(1), "")), s)
        return re.sub(r"\$\((\w+)\)",
                      lambda m: expand(var.get(m.group(1), "")), s)

    return var, expand, text


def objs(words):
    """The C files of the objects among words, in order, once each."""
    files = []
    for w in words.split():
        w = w.replace("$(srcdir)/", "")
        if w.endswith(".o") and w[:-2] + ".c" not in files:
            files.append(w[:-2] + ".c")
    return files


def modules(expand, out):
    """The modules of the Setup files to build in, with their C files."""
    mods, new = [], []
    for setup in ("Modules/Setup.bootstrap.in", "Modules/Setup.stdlib.in"):
        shared = False
        for line in open(setup):
            line = line.split("#", 1)[0].strip()
            if line.startswith("*"):
                shared = line == "*shared*"
                continue
            line = re.sub(r"^@\w+@", "", line)
            words = [w for w in line.split() if not w.startswith("@")]
            if not words or shared:
                continue
            name = words[0]
            if name in out:
                out[name] = False
                continue
            if name not in had:
                new.append(name)
            srcs = ["Modules/" + w for w in words[1:] if w.endswith(".c")]
            key = "MODULE_" + name.upper()
            for dep in ("_DEPS", "_LDEPS"):
                srcs += objs(expand("$(" + key + dep + ")"))
            mods.append((name, srcs))
    for name, unused in out.items():
        if unused:
            warn("plan9/setup leaves out", name, "which CPython no longer has")
    return mods, new


def wrap(name, files):
    return name + "=\\\n" + " \\\n".join("\t" + f for f in files) + "\n"


def frozen():
    import freeze_modules
    lines, done = [], set()
    rule = re.search(r"^Python/frozen_modules/getpath\.h: (\S+)",
                     open("Makefile.pre.in").read(), re.M)
    lines.append("getpath " + rule.group(1))
    root = freeze_modules.ROOT_DIR + "/"
    for spec in freeze_modules.parse_frozen_specs():
        if spec.frozenid in done:
            continue
        done.add(spec.frozenid)
        lines.append(spec.frozenid + " " + spec.pyfile.replace(root, ""))
    return lines


def configc(mods):
    text = open("Modules/config.c.in").read()
    ext = "".join("extern PyObject* PyInit_%s(void);\n" % m for m, s in mods)
    tab = "".join('    {"%s", PyInit_%s},\n' % (m, m) for m, s in mods)
    text = text.replace("/* -- ADDMODULE MARKER 1 -- */\n",
                        ext + "\n/* -- ADDMODULE MARKER 1 -- */\n")
    text = text.replace("/* -- ADDMODULE MARKER 2 -- */\n",
                        tab + "\n/* -- ADDMODULE MARKER 2 -- */\n")
    return text.replace("/* !!! !!! !!! This file is edited by the makesetup"
                        " script !!! !!! !!! */",
                        "/* Made by plan9/gen.py from Modules/config.c.in */")


def pyconfig():
    """pyconfig.h.in with plan9/defines, as configure writes it."""
    defs = {}
    for line in open("plan9/defines"):
        line = line.rstrip()
        if line and not line.startswith("#"):
            name, _, value = line.partition(" ")
            defs[name] = value
    used = set()
    lines = ["/* pyconfig.h.  Generated from pyconfig.h.in by configure.  */"]
    for line in open("pyconfig.h.in").read().split("\n"):
        m = re.match(r"#( *)undef (\w+)$", line.strip())
        if m:
            sp, name = m.groups()
            indent = line[:line.index("#")]
            if name in defs:
                used.add(name)
                v = defs[name]
                line = indent + "#" + sp + "define " + name + (" " + v if v else "")
            else:
                line = indent + "/* #" + sp + "undef " + name + " */"
        lines.append(line)
    for name in defs:
        if name not in used:
            warn("plan9/defines has", name, "which pyconfig.h.in no longer has")
    return "\n".join(lines)


had = set(re.findall(r'^    \{"(\w+)", PyInit_', open("plan9/config.c").read(),
                     re.M))


def sysconfigdata(version):
    import sysconfig
    v = sysconfig.parse_config_h(open("plan9/pyconfig.h"))
    v.update(VERSION=version, prefix="/sys", exec_prefix="/sys", CC="clang",
             CFLAGS="", LDFLAGS="", EXT_SUFFIX=".so", SHLIB_SUFFIX=".so",
             SOABI="", MULTIARCH="", LIBDIR="/sys/lib", Py_ENABLE_SHARED=0,
             CONFIG_ARGS="", HOST_GNU_TYPE="amd64-plan9")
    return ("# Made by plan9/gen.py from plan9/pyconfig.h.\n"
            "build_time_vars = " + pprint.pformat(v) + "\n")


def main():
    full = re.search(r'#define PY_VERSION\s+"([^"+]+)',
                     open("Include/patchlevel.h").read()).group(1)
    version = ".".join(full.split(".")[:2])
    release = open("plan9/release").read().strip()
    if not release.startswith(full + "-"):
        warn("plan9/release is", release, "but CPython is", full)
    subst, out = answers()
    var, expand, text = makevars(subst)
    core = objs(expand("$(LIBRARY_OBJS_OMIT_FROZEN)").replace(
        "$(MODOBJS)", ""))
    core = ["plan9/config.c" if f == "Modules/config.c" else f for f in core]
    mods, new = modules(expand, out)
    modfiles = []
    for name, srcs in mods:
        for s in srcs:
            if s not in modfiles and s not in core:
                modfiles.append(s)
    python = ["Programs/python.c"] + [
        f for f in objs(expand("$(LIBRARY_OBJS)")) if f not in core
        and f != "Modules/config.c" and f not in modfiles]
    rule = re.search(r"^Programs/_freeze_module: (.*)", text, re.M).group(1)
    freeze = objs(rule)

    with open("plan9/files", "w") as f:
        f.write("# Made by plan9/gen.py from Makefile.pre.in and Modules/Setup*:\n"
                "# CORE, the interpreter, and MODULES, the modules built into it\n"
                "# (with the test suite's); PYTHON and FREEZE, the files that differ\n"
                "# between python and _freeze_module, which freezes the modules\n"
                "# python starts with.\n\n")
        f.write("VERSION=" + version + "\n\n")
        f.write(wrap("CORE", sorted(core)) + "\n")
        f.write(wrap("MODULES", modfiles) + "\n")
        f.write("PYTHON=" + " ".join(python) + "\n")
        f.write("FREEZE=" + " ".join(freeze) + "\n")
    with open("plan9/frozen", "w") as f:
        f.write("# Made by plan9/gen.py: the modules python starts with, frozen\n"
                "# into it: name and source.\n")
        f.write("\n".join(frozen()) + "\n")
    with open("plan9/config.c", "w") as f:
        f.write(configc(mods))
    with open("plan9/pyconfig.h", "w") as f:
        f.write(pyconfig())
    with open("plan9/_sysconfigdata__plan9_.py", "w") as f:
        f.write(sysconfigdata(version))
    for name in new:
        warn("new module", name, "is built in; plan9/setup can leave it out")


main()
