# 第 5 天：SPARQL 基础

- 第 5 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 18 分钟，阅读 10 分钟，练习 27 分钟，自测 5 分钟）；选做另加 20 分钟
- 今天学会查图：`SELECT`、`WHERE`、`FILTER`、`OPTIONAL`

## 主题

### SPARQL 的核心想法：画一个带空位的图去匹配

**SPARQL** 是 RDF 的查询语言，地位相当于关系数据库的 SQL。它的核心想法很简单：你写出一组三元组，把不知道的位置换成变量（以 `?` 开头），查询引擎在图里找出所有能填上这些空位的组合。

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?orderId ?status ?total
WHERE {
  ?order a shop:Order ;
         shop:orderId ?orderId ;
         shop:status ?status ;
         shop:total ?total .
}
ORDER BY ?orderId
```

`WHERE` 里面的写法就是 Turtle，分号、逗号、`a` 都照旧。这四个三元组模式都以 `?order` 开头，意思是"找一个东西，它是订单，并且有编号、状态、总金额"。对参考数据（[examples/day04/shop.ttl](examples/day04/shop.ttl) 加 [examples/day04/shop-data.ttl](examples/day04/shop-data.ttl)）的结果：

```
orderId	status	total
O9001	pending	458.00
O9002	delivered	399.00
O9003	pending	1299.00
（共 3 行）
```

和 SQL 对照着记：

| SQL | SPARQL |
|---|---|
| `SELECT 列` | `SELECT ?变量` |
| `FROM 表 JOIN 表 ON ...` | `WHERE { 三元组模式 }`，共用同一个变量就是 join |
| `WHERE 条件` | `FILTER (条件)` |
| `LEFT JOIN` | `OPTIONAL { ... }` |
| `ORDER BY`、`LIMIT` | `ORDER BY`、`LIMIT`，一样 |

### join：共用变量

没有 `JOIN` 关键字。两个模式里出现同一个变量，就是按它连接：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?orderId ?total ?customerName
WHERE {
  ?order a shop:Order ;
         shop:orderId ?orderId ;
         shop:total ?total ;
         shop:placedBy ?customer .
  ?customer shop:customerName ?customerName .
  FILTER (?total > 400)
}
ORDER BY DESC(?total)
```

`?customer` 在第一组模式里是订单的下单客户，在第二个模式里是有姓名的东西。同一个变量把订单和客户连了起来。`FILTER` 再把总金额不超过 400 的去掉。结果：

```
orderId	total	customerName
O9003	1299.00	林小雨
O9001	458.00	林小雨
（共 2 行）
```

`FILTER` 里常用的写法：比较 `> < >= <= = !=`，逻辑 `&& || !`，字符串 `CONTAINS(?s, "键盘")`、`STRSTARTS(?s, "O9")`、`REGEX(?s, "^O9")`。

### OPTIONAL：有就带上，没有也别丢

周明没有邮箱。如果把 `shop:email ?email` 直接写进 `WHERE`，周明这一行会整个消失，因为他匹配不上这个模式。想保留他，用 `OPTIONAL`：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?customerName ?email
WHERE {
  ?customer a shop:Customer ;
            shop:customerName ?customerName .
  OPTIONAL { ?customer shop:email ?email }
}
ORDER BY ?customerName
```

```
customerName	email
周明	
林小雨	lin@example.com
陈静	chen@example.com
（共 3 行）
```

周明那一行的 `?email` 是空的（未绑定）。这对应 SQL 的 `LEFT JOIN`。

### 一个陷阱：SPARQL 默认不做推理

昨天学了子类推理。那么"查所有商品"是不是这样写？

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?product ?name
WHERE {
  ?product a shop:Product ;
           shop:productName ?name .
}
```

结果是 **0 行**。数据里写的是 `shop:p100 a shop:PhysicalProduct`，没有一条三元组直接说"p100 是 Product"。SPARQL 只匹配图里实际存在的三元组，rdflib 的查询引擎不会替你做 RDFS 推理。

解决办法有两个：先跑推理把新事实加进图里再查；或者在查询里自己沿着子类关系走。后一种明天学（属性路径）。今天先记住这个现象：**查不到，不一定是数据没有，可能是事实需要推理才有。**

### Wikidata：一个现成的大图

[Wikidata](https://query.wikidata.org/) 是维基百科背后的公开知识图谱，有上亿条事实，在浏览器里就能查。它的命名方式和我们不同：东西和属性都用编号，`wd:Q146` 是家猫，`wdt:P31` 是"是……的实例"（相当于 `rdf:type`）。在查询页面里输入 `wd:` 或 `wdt:` 后按 Ctrl+空格可以按名字搜编号。前缀不用自己声明。

```sparql
# 列出 5 只"家猫"的实例
SELECT ?item ?itemLabel
WHERE {
  ?item wdt:P31 wd:Q146 .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "zh,en" . }
}
LIMIT 5
```

`SERVICE wikibase:label` 那一行是 Wikidata 特有的写法：它会自动给 `?item` 配一个 `?itemLabel`，值是这个东西的中文名（没有中文就用英文）。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [Wikidata SPARQL 教程](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial) | [SPARQL basics](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#SPARQL_basics) 和 [Our first query](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#Our_first_query) | 必读 | 7 分钟 |
| 同上 | [OPTIONAL](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#OPTIONAL) | 必读 | 3 分钟 |
| 同上 | [Expressions, FILTER and BIND](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#Expressions,_FILTER_and_BIND) 和 [ORDER and LIMIT](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#ORDER_and_LIMIT) | 选读 | 10 分钟 |
| [RDFLib 文档](https://rdflib.readthedocs.io/en/stable/) | [Querying with SPARQL](https://rdflib.readthedocs.io/en/stable/intro_to_sparql/) | 选读 | 5 分钟 |

## 练习

还没有自己的 `shop.ttl` 和 `shop-data.ttl` 的话，今天可以先用参考数据（[examples/day04/shop.ttl](examples/day04/shop.ttl) 和 [examples/day04/shop-data.ttl](examples/day04/shop-data.ttl)）做练习。交的时候说一声用的是参考数据，我就按参考数据重跑。

### 第 1 步：准备查询脚本（约 3 分钟）

在工作目录里新建 `run_query.py`（和 [examples/run_query.py](examples/run_query.py) 相同）。它把几个 Turtle 文件读进同一张图，执行一个查询文件，打印结果：

```python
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
```

### 第 2 步：照着跑通四个示例查询（约 8 分钟）

```bash
mkdir -p queries
```

把上面"主题"里的四个查询分别存成 `queries/q1-orders.rq`、`queries/q2-filter.rq`、`queries/q3-optional.rq`、`queries/q4-no-inference.rq`（参考文件在 [examples/day05/](examples/day05/)），然后对你自己的数据跑：

```bash
python run_query.py queries/q1-orders.rq shop.ttl shop-data.ttl
```

你的数据和参考数据不同，所以行数会不同。逐个确认结果和你数据里的事实一致。`q4` 应当是 0 行（前提是你昨天把商品的类型改成了 `PhysicalProduct` 或 `DigitalProduct`）。

`q4` 以外的示例返回 0 行时，先看你的本体里有没有查询用到的属性名（`status`、`total`、`customerName`、`email`）。属性名不同，就把查询里的换成你的。查询里写死的值（例如 `q2` 里的 400）也可以换成适合你数据的。

### 第 3 步：自己写 3 个查询（约 10 分钟）

在 `queries/` 下新建 `my-1.rq`、`my-2.rq`、`my-3.rq`。每个文件第一行用注释写明它回答什么问题。要求：

- 一个用到 `FILTER`。例如：单价低于 100 元的商品。
- 一个用到 `OPTIONAL`。例如：所有订单和它的付款编号，没有付款记录的订单也列出来。
- 一个把两个类连起来（共用变量）。例如：每个订单里有哪些商品，列出订单编号和商品名称。

这三个例子用的是参考本体里的属性。你的本体里没有对应的属性时，有两个办法：换成你已有的属性，问一个类似的问题；或者先把缺的属性补进 `terms.md`、`shop.ttl` 和 `shop-data.ttl`，再写查询。

`OPTIONAL` 那个例子要注意方向。`shop:paysFor` 是从付款指向订单的，订单身上没有指向付款的属性。所以"订单的付款"要写成 `?payment shop:paysFor ?order`，并且和取付款编号的那一行放进同一个 `OPTIONAL { }`：

```sparql
OPTIONAL {
  ?payment shop:paysFor ?order ;
           shop:paymentId ?paymentId .
}
```

数据里一笔付款都没有时，这一列会全部留空。想看到"有的订单有、有的没有"的对比，就在 `shop-data.ttl` 里加一笔付款。

每个都跑通，把输出存下来：

```bash
python run_query.py queries/my-1.rq shop.ttl shop-data.ttl > queries/my-1.out.txt
```

还有两条照着来（和页末"当天产出"的合格标准是同一套）：

- 每个查询至少返回 1 行。
- 查询的结果要确实回答第一行注释里写的问题。

### 第 4 步：在 Wikidata 上跑 2 个查询（约 6 分钟）

打开 [Wikidata 查询服务](https://query.wikidata.org/)，把下面两个查询分别粘进去，点左侧的运行按钮：

1. 上面"主题"里的家猫查询（[examples/day05/wikidata/w1-cats.rq](examples/day05/wikidata/w1-cats.rq)）。
2. 国家和首都（[examples/day05/wikidata/w2-capitals.rq](examples/day05/wikidata/w2-capitals.rq)）：

```sparql
SELECT ?countryLabel ?capitalLabel
WHERE {
  ?country wdt:P31 wd:Q6256 ;
           wdt:P36 ?capital .
  SERVICE wikibase:label { bd:serviceParam wikibase:language "zh,en" . }
}
ORDER BY ?countryLabel
LIMIT 10
```

第二个查询里，`?country` 既是"国家的实例"，又是"有首都的东西"，和你在小网店里做的 join 是同一种写法。把每个查询返回的前 3 行抄进 `queries/wikidata.md`。Wikidata 的数据一直在变，你看到的具体行可能和别人不同，这是正常的。

`queries/wikidata.md` 里除了结果，还要有这 2 个查询的文本（查询文本里有 `wdt:`），各附前 3 行结果（和页末"当天产出"的合格标准是同一条）。

### 选做：再跑 3 个 Wikidata 查询（约 20 分钟）

[examples/day05/wikidata/](examples/day05/wikidata/) 里还有三个：`w3-big-countries.rq`（`FILTER`，人口过亿的国家）、`w4-optional.rq`（`OPTIONAL`，国家和官方网站）、`w5-subclasses.rq`（编程语言的直接子类）。跑通后，试着改一个：把人口门槛改成 5000 万，或者把 `wd:Q6256` 换成你用 Ctrl+空格搜到的另一个类。

## 当天产出

**交 `queries/` 目录下的 3 个自己写的查询（`my-1.rq` 到 `my-3.rq`）、它们各自的输出，以及 `queries/wikidata.md`。**

合格标准（全部满足才算合格）：

1. 三个 `.rq` 文件对你昨天的 `shop.ttl` 加 `shop-data.ttl` 都能执行，不报错，每个至少返回 1 行。
2. 每个文件第一行是注释，写明这个查询回答什么问题；查询的结果确实回答了这个问题。
3. 三个查询里，至少一个用了 `FILTER`，至少一个用了 `OPTIONAL`，至少一个靠共用变量连接了两个不同的类。
4. 你交的输出和我用同样的文件重跑得到的输出一致。
5. `queries/wikidata.md` 里有 2 个在 Wikidata 上跑过的查询（查询文本里有 `wdt:`），各附前 3 行结果。

## 自测题

**1. SPARQL 里怎么表达 SQL 的 JOIN？**

<details>
<summary>答案</summary>

没有 JOIN 关键字。在两个三元组模式里用同一个变量，查询引擎就按这个变量把它们连起来。

</details>

**2. 把 `OPTIONAL { ?customer shop:email ?email }` 改成普通的 `?customer shop:email ?email .`，参考数据的结果从 3 行变成几行？为什么？**

<details>
<summary>答案</summary>

变成 2 行。周明没有邮箱，匹配不上这个模式，整行被丢掉。只剩林小雨和陈静。

</details>

**3. 为什么 `?product a shop:Product` 在参考数据上查出 0 行？**

<details>
<summary>答案</summary>

数据里商品的类型写的是 `shop:PhysicalProduct` 或 `shop:DigitalProduct`。"它们也是 Product"需要靠 `rdfs:subClassOf` 推理才能得出，而 SPARQL 只匹配图里实际存在的三元组，不做推理。

</details>

**4. 在 Wikidata 里，`wdt:P31` 相当于我们学过的哪个词？**

<details>
<summary>答案</summary>

相当于 `rdf:type`（Turtle 里的 `a`），意思是"是……的实例"。

</details>

**5. 写出一个 `FILTER`，只保留订单编号以 "O90" 开头的订单（变量是 `?orderId`）。**

<details>
<summary>答案</summary>

`FILTER (STRSTARTS(?orderId, "O90"))`。写成 `FILTER (REGEX(?orderId, "^O90"))` 也对。

</details>
