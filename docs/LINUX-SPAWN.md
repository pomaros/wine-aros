<!-- SPDX-License-Identifier: MIT -->
<!-- Copyright (c) 2026 John Knipper -->

# Small process relay on LinuxHost

LinuxHost currently implements fork by copying committed private pages. The
installed Battle.net client exhausted its roughly5GiB page arena during the
second of Wine's two forks, before its browser child could exec. Batching copies
does not reduce that memory requirement.

Linux patch0004 adds an explicit opt-in: Unix environment
`WINE_AROS_SPAWN_RELAY=/usr/bin/wine-spawn-relay`. Without a nonempty setting,
Wine retains its original path. Build the corresponding relay:

```sh
musl-clang -Wall -Wextra -Werror -O2 -static \
  tools/linux-spawn-relay.c -o wine-spawn-relay
```

Install the relay and the matching rebuilt Unix ntdll only after all old Wine
controllers have exited, or with the isolated VM stopped. Keep the previous
ntdll and its identity for rollback. Pass the opt-in through LinuxHost `--env`.

The Wine parent prepares argv, a private environment vector, architecture-specific
and fallback loader names, and inherited descriptors. It blocks its signals,
then uses CLONE_VM|CLONE_VFORK|SIGCHLD with a separate stack. That child only
clears CLOEXEC on the descriptors needed by the relay and calls execve/_exit.
It does not allocate, call Wine, change environment or reset signal actions.
The parent resumes only when the borrowing child has exec'd or exited, restores
its mask, frees preparation storage and reaps the relay.

The relay is a small freshly loaded program. It forks to detach, sets the
requested session/stdin/stdout/current directory, and executes the selected Wine
loader with preloader and alternate-loader fallbacks. Thus the only remaining
fork copies the relay's small image. Child initialization continues through the
normal Wine server socket and Windows process handshake. Exec or detach failures
are still subject to that handshake; relay exit0 alone does not establish that
the final Windows program started. stderr retains the inherited behavior.

An initial posix_spawn variant was rejected: musl's child resets signal actions
before exec, but LinuxHost's musl transport stores those actions in a process-global
array still shared through CLONE_VM. This overwrites the Wine parent's handlers.
The revised callback avoids modifying that array; it does not fix the general
musl posix_spawn signal-state defect or implement kernel fork copy-on-write.

Diagnostic evidence is retained in Build/w-wine-spawn-build1. The standalone
Linux relay fixture launches from a96MiB parent and verifies argument boundaries,
environment, CLOEXEC descriptor survival, directory, session, stdin and stdout.
Both cases pass (261/170ms), with only2ms relay-image forks. The revised Wine
path passes the actual PE32 memory-protection fixture and cross-process HTTP
fixture. No fatal service startup is observed in that revised run. The initial
posix_spawn run is explicitly rejected despite its narrow memory fixture passing.
inputs.json binds source, helper, current/rejected ntdll, controller and kernel.
commands.txt retains the diagnostic link recipe; replay.txt checks the complete
Linux patch queue against pinned Wine11.0 and the mapping prerequisite.
Actual Battle.net login, whole-client startup performance, other operating
systems and native M1 execution require separate validation.
