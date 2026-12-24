"""把一个或多个 Turtle 文件读进同一张图，执行一个 SPARQL 查询并打印结果。
用法: python run_query.py <查询.rq> <文件1.ttl> [文件2.ttl ...]"""
import sys
from rdflib import Graph, Literal


def show(value, graph):
    if value is None:
        return ""
    if isinstance(value, Literal):
        return str(value)
    return value.n3(graph.namespace_manager)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    g = Graph()
    for path in sys.argv[2:]:
        g.parse(path, format="turtle")
    with open(sys.argv[1], encoding="utf-8") as f:
        result = g.query(f.read())
    if result.type == "CONSTRUCT":
        out = Graph()
        for prefix, ns in g.namespaces():
            out.bind(prefix, ns)
        for triple in result:
            out.add(triple)
        print(out.serialize(format="turtle").strip())
        print(f"（共 {len(out)} 条三元组）")
    elif result.type == "ASK":
        print(result.askAnswer)
    else:
        rows = list(result)
        print("\t".join(str(v) for v in result.vars))
        for row in rows:
            print("\t".join(show(v, g) for v in row))
        print(f"（共 {len(rows)} 行）")


if __name__ == "__main__":
    main()
