#!/usr/bin/env sh
# `diff` two files with unified output and +/- for added/removed lines.
# Output for use in Markdown `diff` code sections.

[ $# -ne 2 ] && echo usage: makediff.sh OldFile NewFile && exit 1
[ ! -f $1  ] && echo \'$1\' file not found && exit 1
[ ! -f $2  ] && echo \'$2\' file not found && exit 1

diff --old-line-format       "- %L" \
     --new-line-format       "+ %L" \
     --unchanged-line-format "  %L" \
     $1 $2