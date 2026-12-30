#!/bin/bash
exec gcc-16 -fsanitize=undefined,pointer-overflow -fno-sanitize-recover=all "$@"
