#!/bin/bash
exec /usr/bin/clang -fsanitize=undefined,pointer-overflow -fno-sanitize-recover=all "$@"
