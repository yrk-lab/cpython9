/*
 * What cxx9's c++l writes for a program that starts threads: main runs
 * on a stack in shared memory, which the threads can see.
 */
typedef void (*Fn)(void);
struct Libthread;

extern void	__cxx_runmain(void (*)(void*), void*);

Fn	*_cxxinit[] = {0};
void	(*_cxxrunmain)(void (*)(void*), void*) = __cxx_runmain;
struct Libthread	*_cxxlt = 0;
void	*(*_cxxlteh)(void) = 0;
