#!/usr/bin/env bash
# 把课程里所有本地例子跑一遍。用法: bash verify_all.sh [python 解释器路径]
# 需要先 pip install rdflib pyshacl owlrl
PY="${1:-python}"
cd "$(dirname "$0")" || exit 1

run() { echo "== $*"; "$@"; echo; }

run "$PY" day03/parse.py day03/shop.ttl
run "$PY" day04/domain_trap.py day03/shop.ttl
run "$PY" infer.py rdfs day04/shop.ttl day04/shop-data.ttl
for q in day05/*.rq day06/*.rq; do
  run "$PY" run_query.py "$q" day04/shop.ttl day04/shop-data.ttl
done
run "$PY" infer.py owl day08/shop.ttl day04/shop-data.ttl
run "$PY" infer.py owl day08/shop.ttl day04/shop-data.ttl day09/owa-demo.ttl
run "$PY" infer.py owl day08/shop.ttl day04/shop-data.ttl day09/owa-demo.ttl day09/different.ttl
run "$PY" day10/validate.py day10/shop-shapes.ttl day08/shop.ttl day04/shop-data.ttl
run "$PY" day10/validate.py day10/shop-shapes.ttl day08/shop.ttl day04/shop-data.ttl day10/bad-data.ttl
for q in day11/*.rq; do
  run "$PY" run_query.py "$q" day11/shop.ttl day11/shop-data.ttl
done
run "$PY" day10/validate.py day10/shop-shapes.ttl day11/shop.ttl day11/shop-data.ttl
run "$PY" infer.py rdfs day11/shop.ttl day11/shop-align.ttl day11/shop-data.ttl
run "$PY" capstone/check_ontology.py day11/shop.ttl
run "$PY" capstone/check_ontology.py capstone/ontology.ttl
for q in capstone/queries/*.rq; do
  run "$PY" run_query.py "$q" capstone/ontology.ttl day11/shop-data.ttl
done
run "$PY" day10/validate.py capstone/ontology.ttl capstone/ontology.ttl day11/shop-data.ttl
run "$PY" day10/validate.py capstone/ontology.ttl capstone/ontology.ttl day11/shop-data.ttl day10/bad-data.ttl

# 小测验用到的例子
run "$PY" day03/parse.py quiz/quiz1-data.ttl
run "$PY" day03/parse.py quiz/quiz1-q4-fixed.ttl
for q in quiz/quiz1-q6.rq quiz/quiz1-q7a.rq quiz/quiz1-q7b.rq quiz/quiz1-q8.rq; do
  run "$PY" run_query.py "$q" quiz/quiz1-data.ttl
done
run "$PY" day10/validate.py quiz/quiz2-q5-shape.ttl day11/shop.ttl day11/shop-data.ttl
run "$PY" day10/validate.py quiz/quiz2-q5-shape.ttl day11/shop.ttl day11/shop-data.ttl quiz/quiz2-q5-bad.ttl
