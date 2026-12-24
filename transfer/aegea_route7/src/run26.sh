set -e
cd /tmp/ae/p26
python3 main26.py > main.out 2>&1
EDITS=/tmp/ae/p26/edits.pkl OUTR=/tmp/ae/p26/region python3 bake26.py > bake.out 2>&1
for v in vol_0_0 vol_1_0 vol_0_1 vol_1_1; do mv /tmp/ae/$v.npy ./; cp -p bak/$v.npy /tmp/ae/; done
md5sum /tmp/ae/vol_0_0.npy /tmp/ae/vol_1_0.npy /tmp/ae/vol_0_1.npy /tmp/ae/vol_1_1.npy | cut -c1-8 | tr '\n' ' '; echo
python3 check26.py 2>&1 | tail -12
