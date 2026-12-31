set -eu
cd "$Z"
python3 preview/app.py serve --port 18779 >preview.log 2>&1 &
test_pid=$!
trap 'kill "$test_pid" 2>/dev/null || true' EXIT
sleep 0.5
grep 18779 preview.log || { cat preview.log;exit 1; }
node test.cjs
