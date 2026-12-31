#!/bin/bash
exec gcc-16 -fsanitize=address -fno-omit-frame-pointer "$@"
