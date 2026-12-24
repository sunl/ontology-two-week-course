"""收尾项目本地自检：按 AWS Context 的 Prepare 清单和本课程的要求检查一个本体文件。
用法: python check_ontology.py ontology.ttl
说明: 这是课程自己写的检查，不是 AWS Context 的校验器。全部通过不保证上传一定成功。"""
import os
import sys
from collections import Counter
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL

SH = Namespace("http://www.w3.org/ns/shacl#")
SKOS = Namespace("http://www.w3.org/2004/02/skos/core#")
SCHEMA_DOMAIN = [URIRef("https://schema.org/domainIncludes"), URIRef("http://schema.org/domainIncludes")]
STANDARD = ("http://www.w3.org/", "https://schema.org/", "http://schema.org/", "http://purl.org/")
MAX_BYTES, MAX_CLASSES, MAX_TRIPLES, MAX_PROPS_PER_CLASS = 400_000, 128, 200_000, 49
TOTAL_CHECKS = 12


def local(iri):
    text = str(iri)
    return text.rsplit("#", 1)[-1] if "#" in text else text.rsplit("/", 1)[-1]


def namespace(iri):
    return str(iri)[: len(str(iri)) - len(local(iri))]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    results = []  # (是否通过, 检查项, 细节)

    def check(ok, name, detail=""):
        results.append((bool(ok), name, detail))

    g = Graph()
    try:
        g.parse(path, format="turtle")
    except Exception as exc:  # 解析失败时后面的检查都没有意义
        print(f"[不通过] 1. 文件是合法的 Turtle：{exc}")
        print(f"通过 0/{TOTAL_CHECKS}")
        sys.exit(1)
    check(True, "文件是合法的 Turtle", f"{len(g)} 条三元组")

    classes = {c for t in (OWL.Class, RDFS.Class) for c in g.subjects(RDF.type, t) if isinstance(c, URIRef)}
    props = {p for t in (OWL.ObjectProperty, OWL.DatatypeProperty, RDF.Property)
             for p in g.subjects(RDF.type, t) if isinstance(p, URIRef)}
    check(classes, "至少声明了一个 owl:Class 或 rdfs:Class", f"{len(classes)} 个类")
    check(10 <= len(classes) <= 20, "类的个数在 10 到 20 之间（课程要求）", f"{len(classes)} 个类")

    def domains(p):
        found = set(g.objects(p, RDFS.domain))
        for pred in SCHEMA_DOMAIN:
            found |= set(g.objects(p, pred))
        return found

    no_domain = sorted(local(p) for p in props if not domains(p))
    check(props and not no_domain, "每个属性都有 rdfs:domain 或 schema:domainIncludes",
          f"{len(props)} 个属性" + (f"，缺 domain：{no_domain}" if no_domain else ""))

    check(not list(g.triples((None, OWL.imports, None))), "没有用 owl:imports")

    own = {namespace(t) for t in classes | props}
    bad_ns = sorted(ns for ns in own if ns.startswith(STANDARD))
    check(len(own) == 1 and not bad_ns, "类和属性都在同一个自己的命名空间里", "，".join(sorted(own)))

    dup_classes = [n for n, c in Counter(local(c) for c in classes).items() if c > 1]
    dup_props = [n for n, c in Counter(local(p) for p in props).items() if c > 1]
    clash = sorted({local(c) for c in classes} & {local(p) for p in props})
    duplicates = dup_classes + dup_props + clash
    check(not duplicates, "类名、属性名没有重复", f"重复：{duplicates}" if duplicates else "")

    def described(term):
        return any(g.objects(term, RDFS.comment)) or any(g.objects(term, SKOS.definition))

    undescribed = sorted(local(t) for t in classes | props if not described(t))
    check(not undescribed, "每个类和属性都有 rdfs:comment 或 skos:definition",
          f"缺定义：{undescribed}" if undescribed else "")

    # 一个类"自己和上级"的集合：沿 subClassOf 和 equivalentClass 往上找
    def ancestors(cls):
        seen, todo = set(), [cls]
        while todo:
            c = todo.pop()
            if c in seen or not isinstance(c, URIRef):
                continue
            seen.add(c)
            todo += list(g.objects(c, RDFS.subClassOf)) + list(g.objects(c, OWL.equivalentClass))
            todo += list(g.subjects(OWL.equivalentClass, c))
        return seen

    def props_of(cls):
        up = ancestors(cls)
        return {p for p in props if domains(p) & up}

    def is_id(p):
        name = local(p)
        return name == "id" or name.endswith("Id") or name.endswith("ID")

    no_id = sorted(local(c) for c in classes if not any(is_id(p) for p in props_of(c)))
    check(not no_id, "每个类（自己或上级类）有一个标识属性（名字是 id 或以 Id 结尾）",
          f"缺标识属性：{no_id}" if no_id else "")

    shapes = [s for s in g.subjects(RDF.type, SH.NodeShape) if any(g.objects(s, SH.targetClass))]
    restrictions = list(g.subjects(RDF.type, OWL.Restriction))
    check(shapes or restrictions, "至少有一条挂在类上的规则（SHACL shape 或 OWL restriction）",
          f"{len(shapes)} 个 shape，{len(restrictions)} 个 restriction")

    size = os.path.getsize(path)
    worst = max((len(props_of(c)) for c in classes), default=0)
    within = (size <= MAX_BYTES and len(classes) <= MAX_CLASSES
              and len(g) <= MAX_TRIPLES and worst <= MAX_PROPS_PER_CLASS)
    check(within, "没有超过文档抽取用途的上限（400 KB、128 个类、每个类 49 个属性）",
          f"{size} 字节，{len(classes)} 个类，单个类最多 {worst} 个属性")

    instances = sorted({local(s) for c in classes for s in g.subjects(RDF.type, c) if isinstance(s, URIRef)})
    check(not instances, "文件里没有实例数据（本体只描述概念）",
          f"发现实例：{instances[:5]}" if instances else "")

    assert len(results) == TOTAL_CHECKS
    for i, (ok, name, detail) in enumerate(results, 1):
        print(f"[{'通过' if ok else '不通过'}] {i}. {name}" + (f"：{detail}" if detail else ""))
    passed = sum(ok for ok, _, _ in results)
    print(f"通过 {passed}/{len(results)}")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
