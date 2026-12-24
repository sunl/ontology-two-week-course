# 小测验 2 答案和评分标准（第 14 天，覆盖第 8 到 14 天）

这份文件给批改的人用，不要在用户交卷前发给用户。

- 共 10 题，每题 10 分，满分 100。70 分及以上为通过。
- 第 5 题的参考答案用 pyshacl 实际跑过。第 7 到 10 题的答案以 AWS Context 官方文档为准，每题附了出处。Ontologies 功能是 preview，批改时如果官方文档已经改了，以当时的文档为准。
- 低于 70 分：告诉用户错在哪几题、对应哪一天，补看之后重做错题。

## 第 1 题（OWL，对应第 8 天）

| 属性 | 答案 |
|---|---|
| `shop:returnedProduct`（range 是 `shop:Product`） | `owl:ObjectProperty` |
| `shop:carrier`（range 是 `xsd:string`） | `owl:DatatypeProperty` |
| `shop:ships`（range 是 `shop:Order`） | `owl:ObjectProperty` |
| `shop:amount`（range 是 `xsd:decimal`） | `owl:DatatypeProperty` |

评分：每个 2.5 分。

## 第 2 题（OWL，对应第 8 天）

**答案：`owl:equivalentClass` 的写法能自动归类。**

- `owl:equivalentClass` 表示充分必要条件：满足条件的就是这个类的成员，所以推理机可以把状态为 pending 的订单归入 `PendingOrder`。
- `rdfs:subClassOf` 加限制只是必要条件：是订单就有下单客户，但有下单客户的东西不一定是订单，推理机不能据此归类。

评分：选对得 4 分；说出"充分必要"对"必要"的区别得 6 分（只说对一半得 3 分）。

## 第 3 题（OWL，对应第 8 天）

**答案：每个退货申请都至少对应一个订单**（它的 `returnsOrder` 至少有一个值属于 `Order`）。

评分：意思对得 10 分。说成"退货申请只能对应订单"（那是 `allValuesFrom` 的意思）得 5 分。说成"有且只有一个订单"得 6 分（多说了"只有一个"）。

## 第 4 题（开放世界，对应第 9 天）

**(1)** 不报错。开放世界下，没写不等于没有，推理机认为订单 A 有一位下单客户，只是不知道是谁。

**(2)** 得出 `x owl:sameAs y`，x 和 y 是同一个个体。原因：函数型属性最多一个值，OWL 又没有唯一名假设，两个名字可以指同一个东西。

**(3)** 声明 `x owl:differentFrom y`（或声明所有个体互不相同）。这样"必须相同"和"声明不同"冲突，本体不一致。

评分：(1) 3 分，(2) 4 分，(3) 3 分。(1) 答"会报错"得 0 分；(2) 答"会报错"得 0 分。

## 第 5 题（SHACL 动手，对应第 10 天）

参考答案（[examples/quiz/quiz2-q5-shape.ttl](../examples/quiz/quiz2-q5-shape.ttl)）：

```turtle
@prefix shop: <https://example.org/shop#> .
@prefix sh:   <http://www.w3.org/ns/shacl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

shop:PaymentShape a sh:NodeShape ;
    sh:targetClass shop:Payment ;
    rdfs:comment "每笔付款对应一个订单，金额大于 0，付款方式是 card 或 wallet。"@zh ;
    sh:property [
        sh:path shop:paysFor ;
        sh:minCount 1 ;
        sh:maxCount 1 ;
        sh:class shop:Order ;
        sh:message "付款必须对应一个订单" ;
    ] ;
    sh:property [
        sh:path shop:amount ;
        sh:minCount 1 ;
        sh:datatype xsd:decimal ;
        sh:minExclusive 0 ;
        sh:message "付款金额必须大于 0" ;
    ] ;
    sh:property [
        sh:path shop:method ;
        sh:minCount 1 ;
        sh:in ( "card" "wallet" ) ;
        sh:message "付款方式只能是 card 或 wallet" ;
    ] .
```

实测：对参考数据（第 11 天的本体和数据）校验，结果是合规。加上坏数据 [examples/quiz/quiz2-q5-bad.ttl](../examples/quiz/quiz2-q5-bad.ttl)（金额 0、方式 cash、没有订单），报 3 条违规，三条规则各一条。

评分：把用户的形状对用户自己的数据重跑；再把 `quiz2-q5-bad.ttl` 里的属性名按用户的本体改一下，一起校验。

- 形状能解析，有 `sh:targetClass` 指向付款类：2 分。
- "对应且只对应一个订单"：`sh:minCount 1` 和 `sh:maxCount 1` 都有得 2 分，再有 `sh:class` 指向订单类得 1 分。
- "金额大于 0"：用 `sh:minExclusive 0` 得 2 分。写成 `sh:minInclusive 0` 得 1 分（那是"不小于 0"）。
- "方式只能是 card 或 wallet"：用 `sh:in` 得 2 分。
- 对用户自己的正常数据校验合规，并且能抓出坏数据：1 分。

属性名和参考答案不同不扣分，以用户自己的本体为准。

## 第 6 题（OWL 和 SHACL，对应第 9、10 天）

- **(a) SHACL。** 这是数据校验。OWL 在开放世界下不会因为缺少一个值而报错。
- **(b) OWL。** 这是归类，用 `owl:equivalentClass` 定义类，由推理机推出成员。
- **(c) OWL。** 这是逻辑一致性检查，用 `owl:disjointWith` 声明互斥，推理机报告不一致。

评分：每小题选对 2 分，理由对 1 分，共 9 分；三个全对再加 1 分。(c) 答"SHACL 也能做"并给出合理做法（例如在实体商品的形状里用 `sh:not` 加 `sh:class` 排除数字商品）的，不扣分。

## 第 7 题（SKOS 和 AWS Context，对应第 11、13 天）

**答案要点：**

- `skos:altLabel` 给一个概念加别名，可以有多个。
- AWS Context 的搜索是按术语的名字和定义找的，不按标签找。`rdfs:label`、`skos:prefLabel`、`skos:altLabel` 只在搜索已经返回这个术语之后，才用来判断问题有没有点到它的名。所以别名要写进定义，搜索才找得到。

出处：[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html) 的 "Questions that use your terms" 一节；[Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html) 的 "Mention other names"。

评分：第一问 3 分。第二问说到"搜索按名字和定义匹配"得 5 分，说到"别名在找到之后才起作用"再得 2 分。

## 第 8 题（AWS Context，对应第 13 天）

| 情况 | 答案 | 依据 |
|---|---|---|
| (a) 用了 `owl:imports` | 错误（`UNSAFE_RDF`） | 文件不能上传 |
| (b) 某个属性没有 `rdfs:comment` | 都没有 | 写定义是建议，不是硬性要求。文档的错误和警告表里没有这一项 |
| (c) 一个类都没声明 | 错误（`NO_CLASSES`） | 至少要声明一个类 |
| (d) 某个类没有标识属性 | 警告（`SYNTHESIZED_NODE_ID`） | AWS Context 会自己加一个 `id` 属性 |

出处：[Errors and warnings after an upload](https://docs.aws.amazon.com/context/latest/userguide/ontology-byo-issues.html)、[Prepare your ontology file](https://docs.aws.amazon.com/context/latest/userguide/ontology-prepare-file.html)。

评分：每个 2.5 分。不要求写出代码名。说明：(b) 的依据是"文档列出的常见错误和警告里没有它"；文档的表标明是"常见"的，不是全部，所以 (b) 答"可能有警告，不确定"并说明理由的，给 1.5 分。

## 第 9 题（AWS Context，对应第 12 天）

**(1)** 用内置本体；自带本体（上传）；从文档归纳。

**(2)** 知识库连接（Amazon Bedrock 托管知识库）。目录连接（例如 AWS Glue Data Catalog）用内置的 Data 本体。

**(3)** 本体导入 Agent Context 之后，AWS Context 提议把目录里的表链接到它们所代表的类，让 agent 能按业务概念找到表。这个过程叫 grounding。

出处：[Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html)。

评分：(1) 每种 1 分，共 3 分。(2) 3 分。(3) 4 分，说到"表"和"类"之间的链接即可。

## 第 10 题（AWS Context，对应第 12、14 天）

**(1)** 这个术语上的规则（完整的规则，用大白话写出，包括从父类继承的）；以及它和其他术语的链接是什么意思（等价、改名、更具体的种类）。

**(2)** 不需要。检索 agent 自己搜图、沿链接走，提问的人用自然语言提问。

**(3)** preview。AWS Context 本身已经正式可用（GA）。

出处：[Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html) 的 Retrieval 一节；[How a custom ontology is used in agentic retrieval](https://docs.aws.amazon.com/context/latest/userguide/agentic-retrieval-custom-ontology.html)；[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)。

评分：(1) 每样 3 分，共 6 分。(2) 2 分。(3) 2 分。

## 成绩记录模板

```
小测验 2：__ / 100
各题得分：1.__ 2.__ 3.__ 4.__ 5.__ 6.__ 7.__ 8.__ 9.__ 10.__
需要补看：第 __ 天（题 __）
```
