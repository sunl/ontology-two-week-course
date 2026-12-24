# 小测验 1 答案和评分标准（第 7 天，覆盖第 1 到 6 天）

这份文件给批改的人用，不要在用户交卷前发给用户。

- 共 10 题，每题 10 分，满分 100。70 分及以上为通过。
- 第 3、6、7、8 题的答案是用 rdflib 对 [examples/quiz/quiz1-data.ttl](../examples/quiz/quiz1-data.ttl) 实际跑出来的。
- 低于 70 分：告诉用户错在哪几题、对应哪一天，补看之后重做错题，重做的题按同样标准给分。

## 第 1 题（概念，对应第 1 天）

**答案：(b)。**

评分：选 (b) 得 10 分，其他 0 分。

说明：(a) 混淆了存储方式，本体和怎么存无关。(c) 两者不是新旧版本的关系。(d) 说反了，只能描述层级的是分类法。

## 第 2 题（建模，对应第 2 天）

| 词 | 答案 |
|---|---|
| `Customer` | 类 |
| `c001` | 实例 |
| `placedBy` | 关系 |
| `total` | 数据属性 |
| `DigitalProduct` | 类 |
| `returnWindowDays` | 数据属性 |

评分：对 6 个得 10 分，对 5 个得 8 分，对 4 个得 6 分，对 3 个得 4 分，更少 0 分。把"关系"写成"对象属性"、"实例"写成"个体"都算对。

## 第 3 题（Turtle，对应第 3 天）

**答案：一共 13 条。`shop:o1` 那一段 6 条。**

明细：o1 有 6 条（类型 1，`placedBy` 1，`contains` 3，`total` 1）；o2 有 3 条；c1 有 1 条；c2 有 2 条；c3 有 1 条。

评分：总数对得 5 分，o1 的条数对得 5 分。

## 第 4 题（Turtle，对应第 3 天）

**两处错误：**

1. `shop:customerName 王芳 ;` 里的字符串没有加引号，应当是 `"王芳"`。
2. `shop:email "wang@example.com"` 这一行后面缺句点。`shop:c9` 这个主语说完了，要用 ` .` 结束，再开始 `shop:o9`。

改正后的版本（[examples/quiz/quiz1-q4-fixed.ttl](../examples/quiz/quiz1-q4-fixed.ttl)，能解析，5 条三元组）：

```turtle
@prefix shop: <https://example.org/shop#> .

shop:c9 a shop:Customer ;
    shop:customerName "王芳" ;
    shop:email "wang@example.com" .

shop:o9 a shop:Order ;
    shop:placedBy shop:c9 .
```

评分：每指出并改对一处得 5 分。只指出没改对的，那一处得 3 分。实测：只改其中一处，文件仍然解析失败。

## 第 5 题（RDFS，对应第 4 天）

**(1)** 推出 `shop:x a shop:Payment`（来自 domain）和 `shop:y a shop:Order`（来自 range）。

**(2)** 不会报错。推理后 `shop:y` 同时是 `Customer` 和 `Order`。RDFS 的 domain 和 range 是推理规则，不是校验规则，它只得出结论，不拒绝数据。

评分：(1) 两条各 3 分，共 6 分。(2) 答"不会报错"得 2 分，理由说到"推理规则不是校验"或"y 会同时属于两个类"再得 2 分。

## 第 6 题（SPARQL，对应第 5 天）

**答案：1 行。`Ann`，`120.50`。**

说明：o1 的总金额 120.50 大于 100，下单客户 c1 的姓名是 Ann。o2 的总金额 80.00 被 `FILTER` 去掉。

评分：行数对得 5 分，内容对得 5 分。

## 第 7 题（SPARQL，对应第 5 天）

**答案：查询 A 返回 1 行（Bob，bob@example.com）。查询 B 返回 3 行（Ann 的邮箱为空；Bob，bob@example.com；Cy 的邮箱为空）。**

解释：A 要求必须有邮箱，没有邮箱的 Ann 和 Cy 匹配不上，整行被丢掉。B 把邮箱放进 `OPTIONAL`，没有邮箱的客户也保留，邮箱那一列为空。

评分：A 的行数对得 3 分，B 的行数对得 3 分，解释说到"OPTIONAL 保留匹配不上的行"或"相当于 LEFT JOIN"得 4 分。

## 第 8 题（SPARQL 动手，对应第 5、6 天）

参考答案（[examples/quiz/quiz1-q8.rq](../examples/quiz/quiz1-q8.rq)）：

```sparql
PREFIX shop: <https://example.org/shop#>
SELECT ?name (COUNT(?o) AS ?orders)
WHERE {
  ?c shop:customerName ?name .
  OPTIONAL { ?o shop:placedBy ?c }
}
GROUP BY ?c ?name
ORDER BY ?name
```

正确结果：

| name | orders |
|---|---|
| Ann | 1 |
| Bob | 1 |
| Cy | 0 |

评分：把用户交的查询对 `quiz1-data.ttl` 重跑一遍。

- 结果是上面三行（顺序不限），得 10 分。写法可以不同，例如用子查询。
- 查询能跑，但漏掉了 Cy（没有用 `OPTIONAL`），得 5 分。
- 用了 `OPTIONAL` 但聚合或分组写错导致结果不对或报错，得 4 分。
- 其他情况 0 到 3 分，按思路酌情给。

关键点：`COUNT(?o)` 只数有值的 `?o`，所以 Cy 得 0。写成 `COUNT(*)` 会让 Cy 得 1，算错，得 5 分。

## 第 9 题（SPARQL，对应第 6 天）

**答案要点：**

- `a` 是 `rdf:type`：从个体走一步到它的类。
- `/` 是"接着走"。
- `rdfs:subClassOf*`：沿子类关系向上走 0 步或多步。
- 合起来：个体的类，或者这个类的任意层上级类。
- 为什么需要：数据里商品的类型写的是 `PhysicalProduct` 或 `DigitalProduct`，没有直接写"是 `Product`"。SPARQL 只匹配图里实际存在的三元组，不做子类推理，所以 `?p a shop:Product` 查不到它们。

评分：三段含义解释对得 5 分（漏"0 步"扣 1 分）。原因说到"SPARQL 不做推理"或"数据里只写了子类"得 5 分。

## 第 10 题（能力问题，对应第 1 天）

**答案：(a) 和 (c) 合格。**

- (b) 不合格："合理"没有标准，是判断或决策问题，数据回答不了。
- (d) 不合格：问的是存储实现（索引），不是业务问题。

评分：四个判断每对一个得 2 分，共 8 分。(b) 和 (d) 的原因各 1 分。

## 成绩记录模板

```
小测验 1：__ / 100
各题得分：1.__ 2.__ 3.__ 4.__ 5.__ 6.__ 7.__ 8.__ 9.__ 10.__
需要补看：第 __ 天（题 __）
```
