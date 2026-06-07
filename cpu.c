#include "cpu.h"
#include <stdio.h>
#include <string.h>

int read_cpu_state(CPUState *state) {
    FILE *fp = fopen("/proc/stat", "r");
    if (!fp) {
        perror("Failed to open /proc/stat");
        return -1;
    }

    char line[256];
    if (fgets(line, sizeof(line), fp) == NULL) {
        fclose(fp);
        return -1;
    }

    // The first line should represent aggregate CPU stats (starting with "cpu")
    if (strncmp(line, "cpu ", 4) != 0) {
        fclose(fp);
        return -1;
    }

    int parsed = sscanf(line, "cpu %llu %llu %llu %llu %llu %llu %llu",
                        &state->user, &state->nice, &state->system,
                        &state->idle, &state->iowait, &state->irq,
                        &state->softirq);

    fclose(fp);

    if (parsed < 7) {
        return -1;
    }

    return 0;
}

double calculate_cpu_usage(const CPUState *prev, const CPUState *curr) {
    unsigned long long prev_busy = prev->user + prev->nice + prev->system + prev->irq + prev->softirq;
    unsigned long long prev_idle = prev->idle + prev->iowait;

    unsigned long long curr_busy = curr->user + curr->nice + curr->system + curr->irq + curr->softirq;
    unsigned long long curr_idle = curr->idle + curr->iowait;

    unsigned long long total_prev = prev_busy + prev_idle;
    unsigned long long total_curr = curr_busy + curr_idle;

    if (total_curr <= total_prev) {
        return 0.0;
    }

    unsigned long long delta_busy = curr_busy - prev_busy;
    unsigned long long delta_total = total_curr - total_prev;

    return ((double)delta_busy / delta_total) * 100.0;
}
