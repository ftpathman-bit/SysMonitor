#ifndef CPU_H
#define CPU_H

typedef struct {
    unsigned long long user;
    unsigned long long nice;
    unsigned long long system;
    unsigned long long idle;
    unsigned long long iowait;
    unsigned long long irq;
    unsigned long long softirq;
} CPUState;

// Reads aggregate CPU statistics from /proc/stat. Returns 0 on success, -1 on failure.
int read_cpu_state(CPUState *state);

// Calculates CPU usage percentage based on two snapshots.
double calculate_cpu_usage(const CPUState *prev, const CPUState *curr);

#endif // CPU_H
