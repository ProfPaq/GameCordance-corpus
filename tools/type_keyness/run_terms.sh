#!/bin/bash
cd /home/claude/types
export PYTHONHASHSEED=0 OMP_NUM_THREADS=1
echo "start $(date +%T)" > run_terms.log
(python3 rebuild5.py en > log_t_en.txt 2>&1; echo "en done $(date +%T)" >> run_terms.log) &
(python3 rebuild5.py fr > log_t_fr.txt 2>&1; echo "fr done $(date +%T)" >> run_terms.log) &
wait
(python3 rebuild5.py de > log_t_de.txt 2>&1; echo "de done $(date +%T)" >> run_terms.log) &
(python3 align_prep.py ja > log_ap_ja.txt 2>&1; echo "align_prep ja done $(date +%T)" >> run_terms.log) &
wait
(python3 align_prep.py en > log_ap_en.txt 2>&1; echo "align_prep en done $(date +%T)" >> run_terms.log) &
(python3 align_prep.py fr > log_ap_fr.txt 2>&1; echo "align_prep fr done $(date +%T)" >> run_terms.log) &
wait
(python3 align_prep.py de > log_ap_de.txt 2>&1; echo "align_prep de done $(date +%T)" >> run_terms.log) &
(python3 ko_prep.py > log_ko.txt 2>&1; echo "ko_prep done $(date +%T)" >> run_terms.log) &
wait
for L in en fr de ko; do python3 align_run.py $L > log_ar_$L.txt 2>&1; echo "align_run $L done $(date +%T)" >> run_terms.log; done
python3 pairtab.py > log_pt.txt 2>&1; echo "pairtab done $(date +%T)" >> run_terms.log
python3 kana_relabel.py > log_kr.txt 2>&1; echo "kana_relabel done $(date +%T)" >> run_terms.log
python3 kana_hand.py > log_kh.txt 2>&1; echo "kana_hand done $(date +%T)" >> run_terms.log
python3 rebuild5.py ja > log_t_ja.txt 2>&1; echo "ja done $(date +%T)" >> run_terms.log
echo "ALL DONE $(date +%T)" >> run_terms.log
