#!/bin/bash
# Run one shard of upstream's valgrind test run inside the Pillow valgrind image:
# every <count>th test file, starting at <index> (1-based), so that each job
# stays inside the time a single CI run is allowed.
#   valgrind-shard.sh <index> <count>
set -e
index=$1
count=$2

source /vpy3/bin/activate
cd /Pillow
make clean

files=$(find Tests -name "test_*.py" | sort | awk -v n="$count" -v i="$index" '(NR - 1) % n == i - 1')

# as the valgrind image's own depends/test.sh
make install-coverage
PYTHONMALLOC=malloc valgrind --suppressions=/depends/python.supp --leak-check=no \
    --log-file=/tmp/valgrind-output \
    python3 -m pytest --no-memcheck -vv --valgrind --valgrind-log=/tmp/valgrind-output $files
