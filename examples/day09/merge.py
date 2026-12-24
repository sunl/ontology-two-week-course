"""把多个 Turtle 文件合并成一个文件，方便在 Protégé 里一次打开。
用法: python merge.py <输出.ttl> <输入1.ttl> [输入2.ttl ...]"""
import sys
from rdflib import Graph

if len(sys.argv) < 3:
    sys.exit(__doc__)
g = Graph()
for path in sys.argv[2:]:
    g.parse(path, format="turtle")
g.serialize(destination=sys.argv[1], format="turtle")
print(f"已写入 {sys.argv[1]}，共 {len(g)} 条三元组")
