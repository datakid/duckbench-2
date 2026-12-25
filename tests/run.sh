set -e
cd "$(dirname "$0")"
npm install --silent
printf "export * from 'arquero';" > a.mjs
npx esbuild a.mjs --bundle --format=esm --outfile=aq.js --log-level=error
npx esbuild node_modules/@duckdb/duckdb-wasm/dist/duckdb-browser.mjs --bundle --format=esm --outfile=duck.js --log-level=error
s=0
python3 st.py || s=1
python3 df.py || s=1
python3 sort.py || s=1
python3 ui.py || s=1
exit $s
