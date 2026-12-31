#!/bin/bash
exec /usr/bin/clang -fsanitize=address -fno-omit-frame-pointer "$@"
