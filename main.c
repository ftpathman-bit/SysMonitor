#include "memory.h"
#include "cpu.h"
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include "raylib.h"

// --- Config Management ---
void load_config(char *theme, float *opacity) {
    strcpy(theme, "cyberpunk");
    *opacity = 0.85f;

    FILE *fp = fopen("config.json", "r");
    if (!fp) return;

    char line[256];
    while (fgets(line, sizeof(line), fp)) {
        if (strstr(line, "\"theme\"")) {
            char val[64];
            if (sscanf(line, " \"theme\": \"%[^\"]\"", val) == 1) {
                strcpy(theme, val);
            }
        } else if (strstr(line, "\"opacity\"")) {
            float val;
            if (sscanf(line, " \"opacity\": %f", &val) == 1) {
                *opacity = val;
            }
        }
    }
    fclose(fp);
}

void save_config(const char *theme, float opacity) {
    FILE *fp = fopen("config.json", "w");
    if (!fp) return;
    fprintf(fp, "{\n");
    fprintf(fp, "  \"theme\": \"%s\",\n", theme);
    fprintf(fp, "  \"opacity\": %.2f,\n", opacity);
    fprintf(fp, "  \"refresh_rate\": 1.0,\n");
    fprintf(fp, "  \"show_cpu\": true,\n");
    fprintf(fp, "  \"show_ram\": true\n");
    fprintf(fp, "}\n");
    fclose(fp);
}

// --- Theme Structure ---
typedef struct {
    Color bg;
    Color border;
    Color base_ring;
    Color cpu;
    Color ram;
    Color text;
    Color sub_text;
} Theme;

Theme get_theme(const char *name) {
    if (strcmp(name, "matrix") == 0) {
        return (Theme){
            (Color){ 5, 11, 5, 255 },
            (Color){ 0, 255, 0, 255 },
            (Color){ 14, 37, 14, 255 },
            (Color){ 51, 255, 51, 255 },
            (Color){ 17, 170, 17, 255 },
            (Color){ 51, 255, 51, 255 },
            (Color){ 0, 153, 0, 255 }
        };
    } else if (strcmp(name, "nordic") == 0) {
        return (Theme){
            (Color){ 46, 52, 64, 255 },
            (Color){ 76, 86, 106, 255 },
            (Color){ 59, 66, 82, 255 },
            (Color){ 136, 192, 208, 255 },
            (Color){ 235, 203, 139, 255 },
            (Color){ 236, 239, 244, 255 },
            (Color){ 216, 222, 233, 255 }
        };
    } else if (strcmp(name, "flame") == 0) {
        return (Theme){
            (Color){ 20, 10, 10, 255 },
            (Color){ 66, 22, 22, 255 },
            (Color){ 40, 18, 18, 255 },
            (Color){ 255, 69, 0, 255 },
            (Color){ 255, 140, 0, 255 },
            (Color){ 255, 228, 225, 255 },
            (Color){ 255, 160, 122, 255 }
        };
    }
    // Cyberpunk Default
    return (Theme){
        (Color){ 15, 17, 26, 255 },
        (Color){ 40, 44, 52, 255 },
        (Color){ 33, 37, 48, 255 },
        (Color){ 0, 229, 255, 255 },
        (Color){ 255, 0, 127, 255 },
        (Color){ 240, 240, 245, 255 },
        (Color){ 140, 143, 160, 255 }
    };
}

int main() {
    char theme_name[32];
    float opacity;
    load_config(theme_name, &opacity);

    // Initialize Window configuration
    SetConfigFlags(FLAG_WINDOW_TRANSPARENT | FLAG_WINDOW_UNDECORATED | FLAG_WINDOW_TOPMOST);
    InitWindow(320, 240, "System Monitor Overlay");
    SetTargetFPS(60);

    MemoryInfo mem_info;
    CPUState cpu_prev, cpu_curr;
    double cpu_usage = 0.0;
    double ram_usage = 0.0;
    int is_settings_mode = 0;

    read_memory_info(&mem_info);
    read_cpu_state(&cpu_prev);

    double last_update_time = GetTime();

    while (!WindowShouldClose()) {
        // --- 1. Window Dragging & Settings Interaction ---
        if (IsMouseButtonPressed(MOUSE_BUTTON_LEFT)) {
            Vector2 mouse_pos = GetMousePosition();
            // Toggle settings screen if clicking gear icon area (top-right corner)
            if (mouse_pos.x >= 280 && mouse_pos.x <= 310 && mouse_pos.y >= 10 && mouse_pos.y <= 35) {
                is_settings_mode = !is_settings_mode;
            } else if (is_settings_mode) {
                // Theme Buttons
                if (mouse_pos.x >= 25 && mouse_pos.x <= 145 && mouse_pos.y >= 65 && mouse_pos.y <= 95) {
                    strcpy(theme_name, "cyberpunk");
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 175 && mouse_pos.x <= 295 && mouse_pos.y >= 65 && mouse_pos.y <= 95) {
                    strcpy(theme_name, "matrix");
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 25 && mouse_pos.x <= 145 && mouse_pos.y >= 105 && mouse_pos.y <= 135) {
                    strcpy(theme_name, "nordic");
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 175 && mouse_pos.x <= 295 && mouse_pos.y >= 105 && mouse_pos.y <= 135) {
                    strcpy(theme_name, "flame");
                    save_config(theme_name, opacity);
                }
                // Opacity Buttons (50%, 70%, 85%, 100%)
                else if (mouse_pos.x >= 25 && mouse_pos.x <= 85 && mouse_pos.y >= 170 && mouse_pos.y <= 195) {
                    opacity = 0.50f;
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 95 && mouse_pos.x <= 155 && mouse_pos.y >= 170 && mouse_pos.y <= 195) {
                    opacity = 0.70f;
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 165 && mouse_pos.x <= 225 && mouse_pos.y >= 170 && mouse_pos.y <= 195) {
                    opacity = 0.85f;
                    save_config(theme_name, opacity);
                } else if (mouse_pos.x >= 235 && mouse_pos.x <= 295 && mouse_pos.y >= 170 && mouse_pos.y <= 195) {
                    opacity = 1.00f;
                    save_config(theme_name, opacity);
                }
                // Back Button
                else if (mouse_pos.x >= 110 && mouse_pos.x <= 210 && mouse_pos.y >= 208 && mouse_pos.y <= 233) {
                    is_settings_mode = 0;
                }
            }
        }

        // Window Dragging logic
        if (IsMouseButtonDown(MOUSE_BUTTON_LEFT)) {
            Vector2 mouse_pos = GetMousePosition();
            // Don't drag if clicking buttons in settings
            if (!(is_settings_mode && mouse_pos.y > 50)) {
                Vector2 delta = GetMouseDelta();
                Vector2 win_pos = GetWindowPosition();
                SetWindowPosition((int)(win_pos.x + delta.x), (int)(win_pos.y + delta.y));
            }
        }

        // --- 2. Dynamic Update ---
        double current_time = GetTime();
        if (current_time - last_update_time >= 1.0) {
            if (read_cpu_state(&cpu_curr) == 0) {
                cpu_usage = calculate_cpu_usage(&cpu_prev, &cpu_curr);
                cpu_prev = cpu_curr;
            }
            if (read_memory_info(&mem_info) == 0) {
                double total_gb = (double)mem_info.mem_total / (1024.0 * 1024.0);
                double avail_gb = (double)mem_info.mem_available / (1024.0 * 1024.0);
                double used_gb = total_gb - avail_gb;
                if (total_gb > 0) {
                    ram_usage = (used_gb / total_gb) * 100.0;
                }
            }
            last_update_time = current_time;
        }

        // Apply theme color parameters
        Theme theme = get_theme(theme_name);
        unsigned char alpha = (unsigned char)(opacity * 255.0f);
        theme.bg.a = alpha;
        theme.border.a = alpha;

        // --- 3. Drawing ---
        BeginDrawing();
        ClearBackground(BLANK);

        // Rounded background card
        DrawRectangleRounded((Rectangle){ 0, 0, 320, 240 }, 0.08f, 4, theme.bg);
        DrawRectangleRoundedLines((Rectangle){ 0, 0, 320, 240 }, 0.08f, 4, 1.5f, theme.border);

        // Header Title
        DrawText("SYSTEM MONITOR", 16, 16, 12, theme.sub_text);

        // Gear/Cog Setting Icon (Top Right)
        const char *gear_text = is_settings_mode ? "X" : "*";
        DrawText(gear_text, 292, 14, 16, theme.text);

        if (is_settings_mode) {
            // --- Settings Screen ---
            DrawText("THEME PRESETS", 160 - MeasureText("THEME PRESETS", 11)/2, 45, 11, theme.text);

            // 4 Theme Preset Buttons
            const char *names[4] = {"cyberpunk", "matrix", "nordic", "flame"};
            Rectangle rects[4] = {
                {25, 65, 120, 30},
                {175, 65, 120, 30},
                {25, 105, 120, 30},
                {175, 105, 120, 30}
            };
            for (int i = 0; i < 4; i++) {
                int active = (strcmp(theme_name, names[i]) == 0);
                Color btn_bg = active ? theme.cpu : theme.base_ring;
                Color btn_fg = active ? theme.bg : theme.sub_text;
                
                DrawRectangleRec(rects[i], btn_bg);
                DrawRectangleLinesEx(rects[i], 1.0f, theme.border);
                
                int tw = MeasureText(names[i], 10);
                DrawText(names[i], (int)(rects[i].x + rects[i].width/2 - tw/2), (int)(rects[i].y + rects[i].height/2 - 5), 10, btn_fg);
            }

            // Opacity Level
            DrawText("OPACITY LEVEL", 160 - MeasureText("OPACITY LEVEL", 11)/2, 150, 11, theme.text);
            float op_vals[4] = {0.50f, 0.70f, 0.85f, 1.00f};
            const char *op_labels[4] = {"50%", "70%", "85%", "100%"};
            for (int i = 0; i < 4; i++) {
                Rectangle r = {25 + i * 70, 168, 60, 25};
                int active = (opacity == op_vals[i]);
                Color btn_bg = active ? theme.ram : theme.base_ring;
                Color btn_fg = active ? theme.bg : theme.sub_text;

                DrawRectangleRec(r, btn_bg);
                DrawRectangleLinesEx(r, 1.0f, theme.border);
                
                int tw = MeasureText(op_labels[i], 9);
                DrawText(op_labels[i], (int)(r.x + r.width/2 - tw/2), (int)(r.y + r.height/2 - 4), 9, btn_fg);
            }

            // Back/Apply Button
            Rectangle r_back = {110, 208, 100, 25};
            DrawRectangleRec(r_back, theme.base_ring);
            DrawRectangleLinesEx(r_back, 1.0f, theme.border);
            int tw_back = MeasureText("APPLY", 11);
            DrawText("APPLY", (int)(r_back.x + r_back.width/2 - tw_back/2), (int)(r_back.y + r_back.height/2 - 5), 11, theme.text);

        } else {
            // --- Stats Screen ---
            // CPU Ring Gauge
            Vector2 cpuCenter = { 80, 110 };
            DrawRing(cpuCenter, 32, 40, 0, 360, 40, theme.base_ring);
            float cpuAngleEnd = -90.0f + ((float)cpu_usage / 100.0f) * 360.0f;
            DrawRing(cpuCenter, 32, 40, -90.0f, cpuAngleEnd, 40, theme.cpu);

            char cpuText[16];
            snprintf(cpuText, sizeof(cpuText), "%d%%", (int)cpu_usage);
            DrawText(cpuText, (int)(cpuCenter.x - MeasureText(cpuText, 16)/2), (int)(cpuCenter.y - 8), 16, theme.text);
            DrawText("CPU", (int)(cpuCenter.x - MeasureText("CPU", 11)/2), (int)(cpuCenter.y + 46), 11, theme.sub_text);

            // RAM Ring Gauge
            Vector2 ramCenter = { 240, 110 };
            DrawRing(ramCenter, 32, 40, 0, 360, 40, theme.base_ring);
            float ramAngleEnd = -90.0f + ((float)ram_usage / 100.0f) * 360.0f;
            DrawRing(ramCenter, 32, 40, -90.0f, ramAngleEnd, 40, theme.ram);

            char ramText[16];
            snprintf(ramText, sizeof(ramText), "%d%%", (int)ram_usage);
            DrawText(ramText, (int)(ramCenter.x - MeasureText(ramText, 16)/2), (int)(ramCenter.y - 8), 16, theme.text);
            DrawText("RAM", (int)(ramCenter.x - MeasureText("RAM", 11)/2), (int)(ramCenter.y + 46), 11, theme.sub_text);

            // Details Footer
            double total_gb = (double)mem_info.mem_total / (1024.0 * 1024.0);
            double avail_gb = (double)mem_info.mem_available / (1024.0 * 1024.0);
            double used_gb = total_gb - avail_gb;

            char memDetails[64];
            snprintf(memDetails, sizeof(memDetails), "Used: %.2f GB / Total: %.2f GB", used_gb, total_gb);
            DrawText(memDetails, (int)(160 - MeasureText(memDetails, 12)/2), 195, 12, theme.text);

            char availDetails[32];
            snprintf(availDetails, sizeof(availDetails), "Available: %.2f GB", avail_gb);
            DrawText(availDetails, (int)(160 - MeasureText(availDetails, 11)/2), 212, 11, theme.sub_text);
        }

        EndDrawing();
    }

    CloseWindow();
    return 0;
}
