"""第 4 天：演示 rdfs:domain 是推理规则，不是校验规则。
用法: python domain_trap.py ../day03/shop.ttl"""
import sys
from rdflib import Graph, Namespace, RDF
import owlrl

SHOP = Namespace("https://example.org/shop#")
g = Graph()
g.parse(sys.argv[1], format="turtle")
# 故意只给 shop:name 声明一个 domain：客户
g.parse(data="""
@prefix shop: <https://example.org/shop#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
shop:name rdfs:domain shop:Customer .
""", format="turtle")

print("推理前，p100 是客户吗？", (SHOP.p100, RDF.type, SHOP.Customer) in g)
owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(g)
print("推理后，p100 是客户吗？", (SHOP.p100, RDF.type, SHOP.Customer) in g)
