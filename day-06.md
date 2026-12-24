# 第 6 天：SPARQL 进阶，把能力问题变成查询

- 第 6 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 20 分钟，阅读 8 分钟，练习 27 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天学聚合、属性路径、否定和 `CONSTRUCT`，然后验收第 1 天写的能力问题

## 主题

下面所有查询的结果，都是对参考数据（[examples/day04/shop.ttl](examples/day04/shop.ttl) 加 [examples/day04/shop-data.ttl](examples/day04/shop-data.ttl)）跑出来的。查询文件在 [examples/day06/](examples/day06/)。

### 聚合：COUNT、SUM、GROUP BY

能力问题"有多少订单还在待处理？一共值多少钱？"：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT (COUNT(?order) AS ?pendingOrders) (SUM(?total) AS ?pendingTotal)
WHERE {
  ?order a shop:Order ;
         shop:status "pending" ;
         shop:total ?total .
}
```

```
pendingOrders	pendingTotal
2	1757.00
（共 1 行）
```

聚合函数有 `COUNT`、`SUM`、`AVG`、`MIN`、`MAX`，结果必须用 `(表达式 AS ?新变量)` 起名。按某个变量分组用 `GROUP BY`，对分组结果再筛选用 `HAVING`。"哪位客户下单最多？"：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?customerName (COUNT(?order) AS ?orders)
WHERE {
  ?order a shop:Order ;
         shop:placedBy ?customer .
  ?customer shop:customerName ?customerName .
}
GROUP BY ?customer ?customerName
ORDER BY DESC(?orders)
LIMIT 1
```

```
customerName	orders
林小雨	2
（共 1 行）
```

和 SQL 一样，`SELECT` 里没有被聚合的变量都要出现在 `GROUP BY` 里。

### 属性路径：一次走多步

**属性路径**（property path）让你在谓语的位置写一条"路线"，不用为中间的每个节点都起变量名。

| 写法 | 意思 | 例子 |
|---|---|---|
| `p1/p2` | 先走 p1，再走 p2 | `shop:contains/shop:coveredBy`：订单 → 商品 → 退货政策 |
| `p*` | 沿 p 走 0 步或多步 | `rdfs:subClassOf*`：自己，或任意层的上级类 |
| `p+` | 沿 p 走 1 步或多步 | `rdfs:subClassOf+`：任意层的上级类，不含自己 |
| `^p` | 反着走 p | `^shop:placedBy`：从客户到他下的订单 |
| `p1\|p2` | 走 p1 或 p2 | `shop:email\|shop:customerName` |

"订单 O9001 里的每件商品，退货期限是几天？"需要从商品走到退货政策，再走到天数：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?productName ?days
WHERE {
  ?order shop:orderId "O9001" ;
         shop:contains ?product .
  ?product shop:productName ?productName ;
           shop:coveredBy/shop:returnWindowDays ?days .
}
ORDER BY ?productName
```

```
productName	days
机械键盘	30
电子书《图数据库入门》	0
（共 2 行）
```

### 用属性路径解决昨天的陷阱

昨天"查所有商品"得到 0 行，因为 SPARQL 不做子类推理。属性路径可以在查询里把这一步补上：

```sparql
PREFIX shop: <https://example.org/shop#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?productName
WHERE {
  ?product a/rdfs:subClassOf* shop:Product ;
           shop:productName ?productName .
}
ORDER BY ?productName
```

`a/rdfs:subClassOf*` 读作：先走一步 `rdf:type` 到达它的类，再沿 `rdfs:subClassOf` 向上走 0 步或多步，最后到达 `shop:Product`。这样直接声明为 `Product` 的和声明为它任意层子类的，都能查到。结果是 3 行：27 寸显示器、机械键盘、电子书《图数据库入门》。

这个写法值得背下来，它是"不依赖推理机也能按父类查"的标准做法。前提是 schema 和数据在同一张图里。

### 否定：FILTER NOT EXISTS

"哪些客户从没下过单？"问的是不存在的东西：

```sparql
PREFIX shop: <https://example.org/shop#>

SELECT ?customerName
WHERE {
  ?customer a shop:Customer ;
            shop:customerName ?customerName .
  FILTER NOT EXISTS { ?order shop:placedBy ?customer }
}
ORDER BY ?customerName
```

结果是 1 行：陈静。

这里有一个概念上的要点，第 9 天会展开：SPARQL 的"没有"是指**这张图里没有这条三元组**，不是"现实中一定没有"。

### CONSTRUCT：查询的结果是一张新图

`SELECT` 返回表格，`CONSTRUCT` 返回三元组。它常用来从已有的事实造出新的、更直接的关系：

```sparql
PREFIX shop: <https://example.org/shop#>

CONSTRUCT { ?customer shop:bought ?product }
WHERE {
  ?order shop:placedBy ?customer ;
         shop:contains ?product .
}
```

```
shop:c001 shop:bought shop:p100,
        shop:p200,
        shop:p300 .

shop:c002 shop:bought shop:p100 .
（共 4 条三元组）
```

原图里没有"客户买过商品"这个关系，`CONSTRUCT` 把"订单的客户"和"订单的商品"两条边压成了一条。另外还有 `ASK`，只回答 true 或 false。

### 能力问题就是本体的验收测试

第 1 天写的能力问题，今天变成可以执行的测试。流程是：

1. 把问题写成查询。
2. 写之前先**用眼睛**从数据里数出正确答案，写在查询文件的注释里。
3. 跑查询，和预期对比。

写不出查询，通常说明本体缺东西（少一个属性、少一个关系）。这是好事：能力问题帮你发现了缺口。回去补 `shop.ttl` 和 `shop-data.ttl`，再来。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [Wikidata SPARQL 教程](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial) | [Grouping](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#Grouping)，读到第一个例子（城市人口）结束 | 必读 | 5 分钟 |
| 同上 | [Instances and classes](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial#Instances_and_classes)，其中讲了属性路径 `wdt:P31/wdt:P279*`，和我们的 `a/rdfs:subClassOf*` 是同一个思路 | 必读 | 3 分钟 |
| [SPARQL 1.1 规范](https://www.w3.org/TR/sparql11-query/#propertypaths) | 第 9 节 Property Paths 的语法表；[第 8 节 Negation](https://www.w3.org/TR/sparql11-query/#negation)；[第 16.2 节 CONSTRUCT](https://www.w3.org/TR/sparql11-query/#construct)（这份不在调研报告的资料表里，是补充的参考） | 选读 | 按需 |

## 练习

### 第 1 步：跑通今天的七个示例（约 8 分钟）

把 [examples/day06/](examples/day06/) 里的查询复制到你的 `queries/` 下，对你自己的数据逐个跑：

```bash
for q in queries/cq*.rq queries/all-products.rq queries/construct-bought.rq; do
  echo "== $q"
  python run_query.py "$q" shop.ttl shop-data.ttl
done
```

你的数据和参考数据不同，结果也不同。对每个查询，先从你的数据里数出正确答案，再看输出对不对。

某个示例返回 0 行（或者计数是 0）时，先看你的本体里有没有查询用到的属性名。属性名不同，就把查询里的换成你的。查询里写死的值（例如 `cq7-returnable.rq` 里的订单编号 `"O9001"`）也换成你数据里有的。

### 第 2 步：从你的 10 个能力问题里挑 5 个（约 2 分钟）

打开第 1 天的 `cq.md`。挑的 5 个里，要有一个计数或求和的、一个跨两步关系的、一个带"没有"或"可能没有"的。

### 第 3 步：每个问题写一个查询文件（约 15 分钟）

文件命名为 `queries/cq-01.rq` 到 `queries/cq-05.rq`。每个文件开头用注释写三样东西：

```sparql
# 能力问题：哪些客户从没下过单？
# 预期结果：1 行，陈静
# 依据：数据里 c003 陈静没有出现在任何 placedBy 的宾语位置
PREFIX shop: <https://example.org/shop#>

SELECT ?customerName
WHERE {
  ...
}
```

"预期结果"必须在跑查询之前写好。

五个查询合起来还要满足下面两条，写的时候就照着来（和页末"当天产出"的合格标准是同一套）：

- 至少一个用了聚合（`COUNT`、`SUM` 等），至少一个用了属性路径（`/`、`*`、`+` 或 `^`），至少一个用了 `FILTER NOT EXISTS` 或 `OPTIONAL`。
- 没有空结果：每个查询至少返回 1 行（"从没下过单的客户"这类问题，数据里要确实有这样的客户）。

### 第 4 步：跑，对比，修（约 2 分钟）

```bash
for q in queries/cq-0*.rq; do echo "== $q"; python run_query.py "$q" shop.ttl shop-data.ttl; done
```

结果和预期不一致时，先判断是查询写错了、数据写错了，还是预期数错了。三种都很常见。

### 选做：把 CONSTRUCT 的结果存成文件再查（约 15 分钟）

把 `construct-bought.rq` 的输出里的 Turtle 部分存成 `bought.ttl`（去掉最后一行"共 N 条三元组"，并在开头补上 `@prefix shop:` 那一行）。然后写一个查询：哪件商品被最多的客户买过？对 `bought.ttl` 跑。体会一下：有了直接的 `shop:bought` 关系，查询短了多少。

## 当天产出

**交 5 个查询文件 `queries/cq-01.rq` 到 `queries/cq-05.rq`**，以及当前版本的 `shop.ttl` 和 `shop-data.ttl`（如果今天为了回答问题改过它们）。

合格标准（全部满足才算合格）：

1. 五个查询对你的 `shop.ttl` 加 `shop-data.ttl` 都能执行，不报错。
2. 每个文件开头有"能力问题""预期结果"两行注释，问题来自你第 1 天的 `cq.md`（可以改过措辞）。
3. 我重跑得到的结果和你写的"预期结果"一致，并且确实回答了那个问题。
4. 五个查询里：至少一个用了聚合（`COUNT`、`SUM` 等），至少一个用了属性路径（`/`、`*`、`+` 或 `^`），至少一个用了 `FILTER NOT EXISTS` 或 `OPTIONAL`。
5. 没有空结果：每个查询至少返回 1 行（"从没下过单的客户"这类问题，数据里要确实有这样的客户）。

## 自测题

**1. `rdfs:subClassOf*` 和 `rdfs:subClassOf+` 有什么区别？**

<details>
<summary>答案</summary>

`*` 是走 0 步或多步，包含起点自己。`+` 是走 1 步或多步，不包含自己。所以 `?c rdfs:subClassOf* shop:Product` 能匹配 `shop:Product` 本身和它的各级子类，换成 `+` 就只匹配子类。

</details>

**2. 属性路径 `shop:returnsOrder/shop:placedBy` 从什么走到什么？**

<details>
<summary>答案</summary>

从退货申请走到订单（`returnsOrder`），再从订单走到下单客户（`placedBy`）。合起来是"这个退货申请是哪位客户提的"。

</details>

**3. 下面的查询哪里有问题？**

```sparql
SELECT ?customerName (COUNT(?order) AS ?orders)
WHERE { ?order shop:placedBy ?c . ?c shop:customerName ?customerName . }
```

<details>
<summary>答案</summary>

用了聚合函数，但 `?customerName` 没有被聚合，也没有出现在 `GROUP BY` 里。要在末尾加 `GROUP BY ?customerName`（更稳妥是 `GROUP BY ?c ?customerName`，避免两位同名客户被合并）。另外还缺 `PREFIX shop:` 声明。

要当心的是：补上 `PREFIX` 之后，rdflib 不会对缺少 `GROUP BY` 报错。在参考数据上它返回一行"林小雨，3"：把全部 3 个订单数在了一起，再随便配上一个姓名。结果看起来像那么回事，其实是错的。按 SPARQL 规范这个查询不合法，换一个查询引擎可能直接报错。

</details>

**4. `SELECT` 和 `CONSTRUCT` 的返回结果各是什么？**

<details>
<summary>答案</summary>

`SELECT` 返回一张表，每行是变量的一组取值。`CONSTRUCT` 返回一张 RDF 图，也就是一组三元组。

</details>

**5. 你写不出某个能力问题的查询，最可能说明什么？**

<details>
<summary>答案</summary>

说明本体或数据缺东西：少了一个类、一个属性或一个关系。应该回去补本体，而不是放弃这个问题。能力问题的作用就是暴露这种缺口。

</details>
