"""第 3 天：解析 Turtle 文件，数三元组，逐条打印。
用法: python parse.py shop.ttl"""
import sys
from rdflib import Graph

g = Graph()
g.parse(sys.argv[1], format="turtle")
print(f"解析成功，共 {len(g)} 条三元组")
for s, p, o in sorted(g):
    print(s.n3(g.namespace_manager), p.n3(g.namespace_manager), o.n3(g.namespace_manager))
