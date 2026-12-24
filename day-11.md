# 第 11 天：知识图谱，把本体和数据合起来

- 第 11 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 18 分钟，阅读 7 分钟，练习 30 分钟，自测 5 分钟）；选做另加 20 分钟
- 今天扩充数据、给概念加别名、看一眼怎么复用别人的词汇。这是进入 AWS Context 之前的最后一块

## 主题

### 知识图谱 = 本体 + 实例数据

到今天你手上有三样东西：

| 文件 | 是什么 | 作用 |
|---|---|---|
| `shop.ttl` | 本体（OWL） | 定义概念、关系和含义 |
| `shop-shapes.ttl` | 规则（SHACL） | 检查数据 |
| `shop-data.ttl` | 实例数据 | 具体的客户、订单、商品 |

把它们读进同一张图，就是一个小型的**知识图谱**（knowledge graph）。"知识图谱"没有一个公认的严格定义，实用的理解是：用图来存放实体和它们之间的关系，并且有一层 schema（本体）说明这些实体和关系是什么意思。

图的好处在跨多步的问题上最明显。"谁申请过退货，退的是什么？"要从退货申请走到订单，再走到客户：

```sparql
PREFIX shop: <https://example.org/shop#>
SELECT ?customerName ?productName ?reason
WHERE {
  ?ret a shop:ReturnRequest ;
       shop:returnsOrder/shop:placedBy ?customer ;
       shop:returnedProduct ?product ;
       shop:reason ?reason .
  ?customer shop:customerName ?customerName .
  ?product  shop:productName ?productName .
}
ORDER BY ?customerName
```

在关系数据库里这是三张表的 join。在图里，`shop:returnsOrder/shop:placedBy` 一条路径就走完了。对今天的参考数据（[examples/day11/shop-data.ttl](examples/day11/shop-data.ttl)，36 个实例）的结果：

```
customerName	productName	reason
周明	机械键盘	按键失灵
赵敏	27 寸显示器	屏幕有坏点
（共 2 行）
```

### SKOS：给概念加别名

人们说话用的词，和本体里的类名常常不一样。客服说"大单"，本体里叫 `HighValueOrder`。**SKOS**（Simple Knowledge Organization System）是一套专门描述"词"的词汇，最常用的是这几个：

| 词 | 作用 |
|---|---|
| `skos:prefLabel` | 首选名称，每种语言一个 |
| `skos:altLabel` | 别名，可以有多个 |
| `skos:definition` | 定义，作用和 `rdfs:comment` 类似 |
| `skos:broader`、`skos:narrower` | 更宽泛、更具体的概念 |
| `skos:exactMatch`、`skos:closeMatch` | 和另一个词汇表里的词含义相同、含义接近 |

给小网店的类加别名（[examples/day11/shop.ttl](examples/day11/shop.ttl) 末尾）：

```turtle
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .

shop:Customer       skos:altLabel "顾客"@zh , "buyer"@en .
shop:Order          skos:altLabel "单子"@zh .
shop:PendingOrder   skos:altLabel "未完成订单"@zh , "open order"@en .
shop:HighValueOrder skos:altLabel "大单"@zh .
shop:ReturnRequest  skos:altLabel "退货单"@zh , "RMA"@en .
```

别名对 agent 很有用：用户问"大单有多少"，agent 靠别名知道说的是 `HighValueOrder`。

这里有一个 AWS Context 特有的细节，先记下，第 13 天要用。它的文档说：搜索是按术语的**名字和定义**找的，不按标签找；`rdfs:label`、`skos:prefLabel`、`skos:altLabel` 这些别名只在搜索已经找到这个术语之后才起作用。所以文档建议在定义里也提一下常用的别名（见 [How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)）。也就是说，别名最好写两遍：`skos:altLabel` 一遍，`rdfs:comment` 的句子里一遍。

### 复用别人的词汇：schema.org

七步法的第 2 步是"考虑复用"。[schema.org](https://schema.org/Order) 是搜索引擎公司共同维护的一套通用词汇，里面已经有 `Order`、`Product`、`Person`。复用有两种做法：

1. **直接用**它的词，不自己定义。
2. **对齐**：保留自己的词，声明它和外部词的关系。

我们用第二种，并且把对齐单独放一个文件 [examples/day11/shop-align.ttl](examples/day11/shop-align.ttl)：

```turtle
@prefix shop:   <https://example.org/shop#> .
@prefix rdfs:   <http://www.w3.org/2000/01/rdf-schema#> .
@prefix schema: <https://schema.org/> .

shop:Customer rdfs:subClassOf schema:Person .
shop:Product  rdfs:subClassOf schema:Product .
shop:Order    rdfs:subClassOf schema:Order .
```

加载这个文件再做 RDFS 推理，每位客户多了一条"是 `schema:Person`"，每个订单多了一条"是 `schema:Order`"，每件商品多了一条"是 `schema:Product`"。参考数据上一共多出 21 条这样的事实。任何认识 schema.org 的程序都能读懂你的数据了。

为什么单独放一个文件：AWS Context 要求上传的本体文件里所有术语都在同一个文件里，不能用 `owl:imports`，并且用自己的命名空间（见 [Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)）。对齐文件引用了外部命名空间，把它分开，`shop.ttl` 就保持干净，第 13 天整理时省事。

### RDF 图和属性图

你可能听说过 Neo4j、Amazon Neptune 这类图数据库，它们常用的是另一种图模型，叫**属性图**（property graph）。两者的区别：

| | RDF 图（这两周学的） | 属性图 |
|---|---|---|
| 基本单位 | 三元组 | 节点和边，各自可以带一组键值对属性 |
| 标识 | 全局唯一的 IRI | 库内部的 ID |
| 边上带属性 | 不直接支持，要绕一下 | 直接支持（例如"下单"这条边上带下单时间） |
| schema 和推理 | 有标准：RDFS、OWL、SHACL | 没有统一标准，各家自定 |
| 查询语言 | SPARQL | Cypher、Gremlin、GQL |
| 强项 | 跨系统合并数据、表达含义、推理 | 图遍历和图算法，上手直观 |

本体属于 RDF 这一边。AWS Context 的文档说，它把导入的本体变成 Amazon Neptune Analytics 图里的节点和边（见 [Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html)）。你不需要管它内部怎么存：你交给它的是 Turtle 写的 OWL 本体，这正是你这两周在写的东西。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [Knowledge Graphs](https://kgbook.org/)（Hogan 等，在线版） | 第 2 章 Data Graphs 的 [2.1 Models](https://kgbook.org/#ssec-graphModels)：对比有向带标签图（RDF 属于这种）和属性图 | 必读 | 7 分钟 |
| 同上 | [2.2 Querying](https://kgbook.org/#ssec-querying)：图查询的一般原理，和你学的 SPARQL 对照着看 | 选读 | 10 分钟 |
| 同上 | 第 4 章里的 [4.1 Ontologies](https://kgbook.org/#ssec-ontologies)：从知识图谱的角度回看本体 | 选读 | 10 分钟 |
| [SKOS Primer](https://www.w3.org/TR/skos-primer/) | 第 2 节 SKOS Essentials 里讲标签的部分（这份不在调研报告的资料表里，是补充的参考） | 选读 | 5 分钟 |

## 练习

### 第 1 步：把数据扩充到 30 个以上的实例（约 15 分钟）

打开 `shop-data.ttl`，把实例加到 30 个以上。建议的规模（和参考文件一致）：6 位客户、5 件商品、2 条退货政策、10 个订单、6 笔付款、5 次发货、2 个退货申请，共 36 个。要求：

- 至少有一位客户没下过单，至少有一个订单没付款。这样"没有"类的问题才有东西可查。
- 至少有 2 个订单的总金额不低于 1000 元，把它们同时声明成大额订单：`shop:o9003 a shop:Order , shop:HighValueOrder ;`
- 订单状态五种都要出现。

写得慢的话，可以先复制参考文件，再改掉至少 10 个实例的内容。

数一下实例总数。先把 [examples/day11/count-all.rq](examples/day11/count-all.rq) 复制到你的 `queries/` 下，再运行：

```bash
python run_query.py queries/count-all.rq shop.ttl shop-data.ttl
```

参考数据的结果是 36。

### 第 2 步：确认扩充后的数据仍然合规（约 3 分钟）

```bash
python validate.py shop-shapes.ttl shop.ttl shop-data.ttl
```

目标是"数据合规: True"。数据多了，更容易暴露出规则或数据的问题。

### 第 2 步之后：重跑第 6 天的 5 个查询，更新预期结果（约 3 分钟）

数据变了，第 6 天的查询结果也可能跟着变。重跑 `queries/cq-01.rq` 到 `cq-05.rq`：`for q in queries/cq-0*.rq; do echo "== $q"; python run_query.py "$q" shop.ttl shop-data.ttl; done`。结果变了的，把文件里的"预期结果"和"依据"两行改成新的。第 13 天会按文件里的"预期结果"来核对。

### 第 3 步：加别名（约 5 分钟）

在 `shop.ttl` 开头加 `@prefix skos:` 声明，在末尾给至少 3 个类加 `skos:altLabel`。想想客服和客户平时怎么称呼这些东西。第一行注释改成 v0.3，`owl:versionInfo` 也改成 "0.3"。

`shop.ttl` 里不要引用 `schema.org` 的内容，也不要写 `owl:imports`（和页末"当天产出"的合格标准是同一条）。

### 第 4 步：写一个跨两步的查询（约 7 分钟）

新建 `queries/two-hop.rq`，回答一个需要连续走两条关系的问题，用属性路径 `/` 来写。可以用上面"谁申请过退货"的例子改，也可以自己想一个，例如：每家承运商配送的订单一共值多少钱（发货 → 订单 → 金额，参考 [examples/day11/carrier-revenue.rq](examples/day11/carrier-revenue.rq)）。跑通并核对结果。

还有两条照着来（和页末"当天产出"的合格标准是同一套）：文件第一行用注释写明它回答什么问题；查询至少返回 1 行。

把 `queries/two-hop.rq` 的输出贴进对话，或存成文件一起交（文件名自定）。

### 选做：做一次对齐（约 20 分钟）

新建 `shop-align.ttl`，把你的 3 个类挂到 schema.org 对应的类下面（先到 [schema.org](https://schema.org/Order) 上搜一下有没有对应的词）。然后：

```bash
python infer.py rdfs shop.ttl shop-align.ttl shop-data.ttl
```

确认输出里出现了 `schema:` 开头的类型。注意不要把对齐写进 `shop.ttl`。

## 当天产出

**交更新后的 `shop.ttl`（v0.3）、`shop-data.ttl`、`queries/two-hop.rq` 和它的输出。**

合格标准（全部满足才算合格）：

1. 两个 Turtle 文件都能解析。
2. `count-all.rq` 对你的文件返回的实例数不少于 30。
3. `python validate.py shop-shapes.ttl shop.ttl shop-data.ttl` 的结果是合规（用你第 10 天交的规则文件，或今天一并更新后的版本）。
4. 数据里至少有一位没下过单的客户，至少有 2 个声明为 `shop:HighValueOrder` 的订单。
5. `shop.ttl` 里至少有 3 个类带 `skos:altLabel`。
6. `queries/two-hop.rq` 能执行，至少返回 1 行，查询里用了属性路径 `/` 连续走了两条关系，文件第一行的注释写明了它回答什么问题，结果和问题对得上。
7. `shop.ttl` 里没有引用 `schema.org` 的内容，也没有 `owl:imports`。

## 自测题

**1. 本体、实例数据、知识图谱三者是什么关系？**

<details>
<summary>答案</summary>

本体定义概念和关系；实例数据是按本体组织的具体事实；两者放进同一张图就是知识图谱。

</details>

**2. `skos:altLabel` 是做什么的？给 `shop:ReturnRequest` 举一个例子。**

<details>
<summary>答案</summary>

给一个概念加别名，一个概念可以有多个。例如 `shop:ReturnRequest skos:altLabel "退货单"@zh , "RMA"@en .`

</details>

**3. 按 AWS Context 文档的说法，只把"大单"写进 `skos:altLabel` 够不够？为什么？**

<details>
<summary>答案</summary>

不够。文档说搜索是按术语的名字和定义找的，标签和别名只在搜索已经找到这个术语之后才起作用。所以应该在定义（`rdfs:comment`）里也提到"大单"这个叫法。

</details>

**4. RDF 图和属性图，各说一个对方没有的强项。**

<details>
<summary>答案</summary>

RDF 图：有全局唯一的 IRI 和标准的 schema、推理、校验语言（RDFS、OWL、SHACL），适合跨系统合并数据和表达含义。属性图：边上可以直接带属性，图遍历和图算法方便，上手直观。

</details>

**5. 为什么把对 schema.org 的对齐单独放在 `shop-align.ttl` 里，不写进 `shop.ttl`？**

<details>
<summary>答案</summary>

`shop.ttl` 之后要上传到 AWS Context，它要求本体的术语都在一个文件里、用自己的命名空间、不能用 `owl:imports`。对齐引用了外部命名空间，分开放可以让本体文件保持自足和干净。

</details>
