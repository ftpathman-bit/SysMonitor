CC = gcc
CFLAGS = -Wall -Wextra -std=c99
LDFLAGS = -lraylib -lGL -lm -lpthread -ldl -lrt -lX11

all: sysmon

sysmon: main.o memory.o cpu.o
	$(CC) $(CFLAGS) -o sysmon main.o memory.o cpu.o $(LDFLAGS)

main.o: main.c memory.h cpu.h
	$(CC) $(CFLAGS) -c main.c

memory.o: memory.c memory.h
	$(CC) $(CFLAGS) -c memory.c

cpu.o: cpu.c cpu.h
	$(CC) $(CFLAGS) -c cpu.c

clean:
	rm -f sysmon *.o
