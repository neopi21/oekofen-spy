#!/bin/bash

dirFolder=reorg
rm $dirFolder/*

for f in touch_2025102*.csv
do
    echo "Processing file: $f"
    tail -n +2 $f | while read line
    do 
        if [ -z "$line" ]; then
            continue
        fi
        arrIN=(${line//;/ })
        dt=${arrIN[0]}
        arrDt=(${dt//./ })
        d=${arrDt[0]}
        m=${arrDt[1]}
        y=${arrDt[2]}
        newDt=$y$m$d
        if [ ! -f $dirFolder/touch_$newDt.csv ]; then
            echo "Creating file: $dirFolder/touch_$newDt.csv"
            cat header.csv > $dirFolder/touch_$newDt.csv
        fi
        echo $line >> $dirFolder/touch_$newDt.csv
    done
done