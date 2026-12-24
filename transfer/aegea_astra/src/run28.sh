set -e
cd /tmp/ae/p28
python3 main28.py > main.out 2>&1
EDITS=/tmp/ae/p28/edits.pkl OUTR=/tmp/ae/p28/region python3 bake28.py > bake.out 2>&1
mv /tmp/ae/vol_1_0.npy ./; cp -p bak/vol_1_0.npy /tmp/ae/
md5sum /tmp/ae/vol_0_0.npy /tmp/ae/vol_1_0.npy /tmp/ae/vol_0_1.npy /tmp/ae/vol_1_1.npy | cut -c1-8 | tr '\n' ' '; echo
python3 check28.py 2>&1 | tail -9
python3 gen28.py 2>&1 | tail -2
