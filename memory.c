#include "memory.h"
#include <stdio.h>
#include <string.h>

int read_memory_info(MemoryInfo *info) {
    FILE *fp = fopen("/proc/meminfo", "r");
    if (!fp) {
        perror("Failed to open /proc/meminfo");
        return -1;
    }

    char line[256];
    int fields_found = 0;

    info->mem_total = 0;
    info->mem_free = 0;
    info->mem_available = 0;

    while (fgets(line, sizeof(line), fp)) {
        if (strncmp(line, "MemTotal:", 9) == 0) {
            sscanf(line, "MemTotal: %lu", &info->mem_total);
            fields_found++;
        } else if (strncmp(line, "MemFree:", 8) == 0) {
            sscanf(line, "MemFree: %lu", &info->mem_free);
            fields_found++;
        } else if (strncmp(line, "MemAvailable:", 13) == 0) {
            sscanf(line, "MemAvailable: %lu", &info->mem_available);
            fields_found++;
        }

        if (fields_found >= 3) {
            break;
        }
    }

    fclose(fp);
    return 0;
}
