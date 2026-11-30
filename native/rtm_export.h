#ifndef RTM_EXPORT_H
#define RTM_EXPORT_H

/* The renderer is loaded with ctypes/dlsym, so every entry point must stay
   exported from the shared library.  Windows spells it __declspec(dllexport);
   ELF/Mach-O builds rely on default visibility plus this attribute, which is
   only meaningful when -fvisibility=hidden is used (build_linux.sh does). */
#if defined(_WIN32)
#  define RTM_EXPORT __declspec(dllexport)
#elif defined(__GNUC__) || defined(__clang__)
#  define RTM_EXPORT __attribute__((visibility("default")))
#else
#  define RTM_EXPORT
#endif

#endif /* RTM_EXPORT_H */
