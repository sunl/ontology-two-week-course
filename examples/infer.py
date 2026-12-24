"""对一个或多个 Turtle 文件做推理，只打印"推理出来的、和小网店有关的新事实"。
用法: python infer.py rdfs|owl <文件1.ttl> [文件2.ttl ...]"""
import sys
from rdflib import Graph, BNode, URIRef, RDF, RDFS, OWL
import owlrl

SHOP = "https://example.org/shop#"
ERROR = URIRef("http://www.daml.org/2002/03/agents/agent-ont#error")
NOISE = {RDFS.Resource, OWL.Thing, RDFS.Class, OWL.Class, RDF.Property,
         OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Nothing}


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("rdfs", "owl"):
        sys.exit(__doc__)
    g = Graph()
    for path in sys.argv[2:]:
        g.parse(path, format="turtle")
    before = set(g)
    semantics = owlrl.RDFS_Semantics if sys.argv[1] == "rdfs" else owlrl.OWLRL_Semantics
    owlrl.DeductiveClosure(semantics).expand(g)

    new = []
    for s, p, o in set(g) - before:
        if isinstance(s, BNode) or isinstance(o, BNode):
            continue
        if not str(s).startswith(SHOP):
            continue
        if p not in (RDF.type, OWL.sameAs) or o in NOISE or s == o:
            continue
        # 只看个体（小写开头的本地名），跳过类和属性自身的推理结果
        if not str(s)[len(SHOP):][:1].islower():
            continue
        new.append((s, p, o))

    nm = g.namespace_manager
    for s, p, o in sorted(new):
        print(s.n3(nm), p.n3(nm), o.n3(nm))
    print(f"（共 {len(new)} 条新事实）")

    # owlrl 把发现的矛盾写成 agent-ont#error 三元组
    errors = sorted({str(o) for o in g.objects(None, ERROR)})
    for e in errors:
        print("发现矛盾:", e)

if __name__ == "__main__":
    main()
