#ifndef MEMORY_H
#define MEMORY_H

typedef struct {
    unsigned long mem_total;
    unsigned long mem_free;
    unsigned long mem_available;
} MemoryInfo;

// Reads memory info from /proc/meminfo. Returns 0 on success, -1 on failure.
int read_memory_info(MemoryInfo *info);

#endif // MEMORY_H
