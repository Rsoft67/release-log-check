#!/bin/sh
# Loghub samples (2,000 labelled lines per system), https://github.com/logpai/loghub
mkdir -p data
for s in Apache BGL Hadoop HDFS Linux Mac OpenSSH OpenStack Spark Thunderbird Windows Zookeeper Proxifier HPC HealthApp Android; do
  curl -s -o "data/$s.csv" "https://raw.githubusercontent.com/logpai/loghub/master/$s/${s}_2k.log_structured.csv"
done
