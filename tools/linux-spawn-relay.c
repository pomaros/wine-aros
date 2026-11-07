/* SPDX-License-Identifier: LGPL-2.1-or-later
 * Copyright (C) 2026 John Knipper
 *
 * Detach from a small, freshly exec'd process instead of duplicating a Wine
 * application's address space. Internal argv: detach stdin stdout cwd
 * preloader alternate-loader loader application [arguments...]. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <signal.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static int number(const char *s, int *value)
{
    char *end;
    long n;
    errno = 0;
    n = strtol(s, &end, 10);
    if (errno || !*s || *end || n < -1 || n > INT_MAX) return 0;
    *value = (int)n;
    return 1;
}

static void try_loader(char *path, char **args, int preload)
{
    args[0] = path;
    if (preload) {
        size_t n = strlen(path);
        char *preloader = malloc(n + sizeof("-preloader"));
        if (preloader) {
            memcpy(preloader, path, n);
            memcpy(preloader + n, "-preloader", sizeof("-preloader"));
            args[-1] = preloader;
            execv(preloader, args - 1);
            free(preloader);
        }
    }
    execv(path, args);
}

int main(int argc, char **argv)
{
    int detach, input, output, directory, preload, nullfd = -1;
    char *alternate, *loader;
    pid_t child;
    if (argc < 9 || !number(argv[1], &detach) || detach > 1 || detach < 0 ||
        !number(argv[2], &input) || !number(argv[3], &output) ||
        !number(argv[4], &directory) || !number(argv[5], &preload) ||
        preload < 0 || preload > 1) return 125;
    child = fork();
    if (child < 0) return 126;
    if (child) return 0;

    signal(SIGPIPE, SIG_DFL);
    if (detach) {
        if (setsid() < 0) _exit(126);
    }
    if (detach || input == -1 || output == -1) {
        nullfd = open("/dev/null", O_RDWR);
        if (nullfd < 0) _exit(126);
    }
    if ((detach || input == -1) && dup2(nullfd, STDIN_FILENO) < 0) _exit(126);
    if (!detach && input != -1 && input != STDIN_FILENO && dup2(input, STDIN_FILENO) < 0) _exit(126);
    if ((detach || output == -1) && dup2(nullfd, STDOUT_FILENO) < 0) _exit(126);
    if (!detach && output != -1 && output != STDOUT_FILENO && dup2(output, STDOUT_FILENO) < 0) _exit(126);
    if (nullfd > STDERR_FILENO) close(nullfd);
    if (input > STDERR_FILENO) close(input);
    if (output > STDERR_FILENO && output != input) close(output);
    if (directory != -1) {
        if (fchdir(directory)) _exit(126);
        if (directory > STDERR_FILENO) close(directory);
    }
    alternate = argv[6];
    loader = argv[7];
    if (*alternate) try_loader(alternate, argv + 7, preload);
    try_loader(loader, argv + 7, preload);
    _exit(127);
}
