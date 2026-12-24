"""用 SHACL 规则校验数据，打印每条违规。
用法: python validate.py <规则.ttl> <本体.ttl> <数据1.ttl> [数据2.ttl ...]"""
import sys
from rdflib import Graph, Namespace, RDF
from pyshacl import validate

SH = Namespace("http://www.w3.org/ns/shacl#")

if len(sys.argv) < 4:
    sys.exit(__doc__)
shapes = Graph().parse(sys.argv[1], format="turtle")
ontology = Graph().parse(sys.argv[2], format="turtle")
data = Graph()
for path in sys.argv[3:]:
    data.parse(path, format="turtle")

conforms, report, _ = validate(data, shacl_graph=shapes, ont_graph=ontology)
print("数据合规:", conforms)
nm = data.namespace_manager
rows = []
for result in report.subjects(RDF.type, SH.ValidationResult):
    node = report.value(result, SH.focusNode)
    path = report.value(result, SH.resultPath)
    message = report.value(result, SH.resultMessage)
    rows.append((node.n3(nm), path.n3(nm) if path is not None else "", str(message)))
for node, path, message in sorted(rows):
    print(f"- {node}  {path}  {message}")
print(f"（共 {len(rows)} 条违规）")
