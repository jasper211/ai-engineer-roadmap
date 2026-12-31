set -eu
cd "$S"
P=$(lsof -nP -iTCP:8769 -sTCP:LISTEN -t)
test "$(lsof -a -p "$P" -d cwd -Fn | sed -n 's/^n//p')" = "$PWD"
ps -p "$P" -o command= | grep -E 'Python app.py serve --port 8769$'
kill -TERM "$P"
sleep 0.5
exec python3 app.py serve --port 8769
