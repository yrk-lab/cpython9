# A cross build of python for 9front amd64 on Linux: the llvm-project
# fork's clang compiles (kencc mode, over cxx9), a Linux 6l links.
#
#	make -f plan9/Makefile T=clangbin R=9front-root L6=6l B=builddir
#
# R holds the clang package's headers and libraries; F is Linux's
# Programs/_freeze_module from a build of the same source, which
# freezes the modules python starts with.  On 9front, plan9/mkfile
# builds it.

include plan9/files

T=/usr/local/bin
R=/9
L6=6l
B=build9
F=_freeze_module
CC=$(T)/clang --target=x86_64-unknown-plan9-kencc --sysroot=$(R)
L=$(R)/amd64/lib/clang/kencc
CFLAGS=-O2 -std=c11 -fno-strict-overflow -DNDEBUG \
	-Wno-unused-parameter -Wno-missing-field-initializers \
	-Iplan9 -IInclude -IInclude/internal -IModules/_hacl -IModules/_hacl/include \
	-IModules/expat -I$(B) -I$(B)/Python -I$(R)/sys/include/clang/kencc-c++/c
GETPATH=-DPYTHONPATH='""' -DPREFIX='"/sys"' -DEXEC_PREFIX='"/sys"' \
	-DVERSION='"$(VERSION)"' -DVPATH='""' -DPLATLIBDIR='"lib"' -DPYTHONFRAMEWORK='""'

# what c++l would make: python starts threads
OBJS=$(patsubst %.c,$(B)/%.6,$(CORE) $(MODULES) $(PYTHON) plan9/threads.c)

$(B)/6.python: $(OBJS) $(L)/callmain.6 $(L)/libc++.a
	$(L6) -o $@ $(L)/callmain.6 $(OBJS) $(L)/libc++.a

FROZEN=$(shell awk '/^[^\#]/ {print "$(B)/Python/frozen_modules/" $$1 ".h"}' plan9/frozen)

$(B)/Python/frozen_modules/%.h: plan9/frozen
	@mkdir -p $(@D)
	$(F) $* `awk '$$1 == "$*" {print $$2}' plan9/frozen` $@

$(B)/Python/frozen.6: $(FROZEN)
$(B)/Modules/getpath.6: $(B)/Python/frozen_modules/getpath.h

# for c++l on 9front, from the top of the source, as CI links
$(B)/link: $(patsubst %.c,$(B)/%.6,$(CORE) $(MODULES) $(PYTHON))
	echo $^ >$@

$(B)/%.6: %.c plan9/pyconfig.h
	@mkdir -p $(@D)
	$(CC) $(CFLAGS) $(KIND) $(DEFS) -c $< -o $@

# the interpreter, or a module built into it
KIND=-DPy_BUILD_CORE
$(patsubst %.c,$(B)/%.6,$(MODULES)): KIND=-DPy_BUILD_CORE_BUILTIN

$(B)/Modules/getpath.6: DEFS=$(GETPATH)
$(B)/Python/getplatform.6: DEFS=-DPLATFORM='"plan9"'
$(B)/Python/sysmodule.6: DEFS=-DABIFLAGS='""'
$(B)/Modules/getbuildinfo.6: DEFS=-DGITVERSION='""' -DGITTAG='""' -DGITBRANCH='""'

# python and its library, in ROOT, as plan9/mkfile installs them
ROOT=root
LIB=$(ROOT)/sys/lib/python$(VERSION)
install:
	mkdir -p $(ROOT)/amd64/bin $(LIB)/lib-dynload
	cp $(B)/6.python $(ROOT)/amd64/bin/python
	cp -r Lib/. $(LIB)
	cp plan9/_sysconfigdata__plan9_.py $(LIB)
