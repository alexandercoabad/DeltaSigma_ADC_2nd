cd "$(dirname "$0")"
for c in "tt 27 3.3 1.8" "ss 125 2.97 1.62" "ss -40 2.97 1.62" "ss 125 3.63 1.62" "ss -40 3.63 1.62" "ff -40 3.63 1.98" "ff 125 3.63 1.98" "ff -40 2.97 1.98" "ff 125 2.97 1.98" "ss 125 2.97 1.98" "ff -40 3.63 1.62" "sf 27 3.3 1.8" "fs 27 3.3 1.8" "tt 27 3.3 1.8 0"; do
  timeout 900 python3 tb_clk33.py $c >> sweep.jsonl 2>>sweep.err
done
echo done > sweep.done
