#include "foundation/freestanding.h"
static fdn_context context = FDN_CONTEXT_INIT;
fdn_context *fdn_hook_context(void) { return &context; }
void *fdn_hook_alloc(size_t size) { (void)size; return NULL; }
void fdn_hook_free(void *value) { (void)value; }
_Noreturn void fdn_hook_panic(fdn_string message, const fdn_panic_location *location) { (void)message; (void)location; __builtin_trap(); }
/* Clang calls this to see whether a product of two 64-bit numbers fits. */
__int128 __multi3(__int128 a, __int128 b) {
    unsigned long long x = (unsigned long long)a, y = (unsigned long long)b, xl = x & 0xffffffff, xh = x >> 32, yl = y & 0xffffffff, yh = y >> 32;
    unsigned long long ll = xl * yl, lh = xl * yh, hl = xh * yl, hh = xh * yh, middle = (ll >> 32) + (lh & 0xffffffff) + (hl & 0xffffffff);
    unsigned long long low = (ll & 0xffffffff) | (middle << 32), high = hh + (lh >> 32) + (hl >> 32) + (middle >> 32);
    high += x * (unsigned long long)((unsigned __int128)b >> 64) + (unsigned long long)((unsigned __int128)a >> 64) * y;
    return (__int128)(((unsigned __int128)high << 64) | low);
}
/* Clang can write a call to this for the copy of a struct. */
void *memcpy(void *target, const void *source, size_t size) {
    unsigned char *to = target;
    const unsigned char *from = source;
    for (size_t i = 0; i < size; i++) to[i] = from[i];
    return target;
}
