# 第 7 天：复盘和小测验 1

- 第 7 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 10 分钟，练习里的整理 20 分钟，小测验 25 分钟，自测 5 分钟）；选做另加 15 分钟
- 今天不学新东西：把前六天串起来，把本体整理成 v0.1，做第一次小测验

## 主题

### 前六天学了什么，一张表串起来

| 天 | 学到的东西 | 一句话 | 留下的文件 |
|---|---|---|---|
| 1 | 本体的六个组成部分，能力问题 | 本体描述概念的含义，能力问题划范围、当验收 | `cq.md` |
| 2 | 七步法，类/属性/关系的判断 | 名词多半是类，动词多半是关系，"是一种"测试 | `terms.md` |
| 3 | RDF 三元组，Turtle | 一切事实都是"主语 谓语 宾语"，数宾语就是数三元组 | `shop-data.ttl` |
| 4 | RDFS | 给词下定义；domain 和 range 是推理规则，不是校验规则 | `shop.ttl` |
| 5 | SPARQL 基础 | 写带变量的三元组去匹配；共用变量就是 join；默认不推理 | `queries/my-*.rq` |
| 6 | SPARQL 进阶 | 聚合、属性路径、否定；能力问题变成可执行的测试 | `queries/cq-*.rq` |

### 四个最容易带到下周的误解

1. **"domain 能防止脏数据。"** 不能。它只会推出"用了这个属性的东西属于这个类"。校验要等第 10 天的 SHACL。
2. **"查不到就是没有。"** SPARQL 只匹配图里实际存在的三元组。需要推理才有的事实（子类的成员也是父类的成员）要么先推理，要么用 `a/rdfs:subClassOf*`。
3. **"本体里要放数据。"** 本体（`shop.ttl`）只描述概念。具体的客户和订单在 `shop-data.ttl`。两者合起来才是知识图谱。
4. **"定义是可有可无的注释。"** `rdfs:comment` 是词的定义，人和 agent 都靠它理解这个词。

### 第二周要去哪

| 天 | 内容 | 和今天的本体的关系 |
|---|---|---|
| 8、9 | OWL 和推理机 | 把 `shop.ttl` 从 RDFS 升级到 OWL，加上等价、互斥、限制 |
| 10 | SHACL | 给本体配上校验规则 |
| 11 | 知识图谱 | 扩充数据，加别名，对齐 schema.org |
| 12 到 14 | AWS Context | 把本体整理成它要求的样子，上传，让 agent 用上 |

所以今天整理出的 v0.1 是第二周所有工作的起点。

### v0.1 的整理清单

逐条过一遍你的 `shop.ttl` 和 `shop-data.ttl`：

- [ ] 文件第一行加注释 `# 小网店本体 v0.1`。
- [ ] 每个类都有 `rdfs:label` 和 `rdfs:comment`，定义读起来是一句完整的话。
- [ ] 每个属性都有 `rdfs:domain`、`rdfs:range`、`rdfs:comment`。
- [ ] 每个类有一个编号属性（`customerId`、`orderId` 这类）。
- [ ] 属性名在整个本体里不重复，没有共用的 `name`。
- [ ] `shop.ttl` 里没有实例；`shop-data.ttl` 里没有类和属性的定义。
- [ ] `shop-data.ttl` 用到的每个属性都在 `shop.ttl` 里声明过。
- [ ] 第 6 天的 5 个能力问题查询全部还能跑出预期结果。

## 阅读

今天没有必读。下面是给想补课的人的：

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/) | 第 3 节 [RDF Data Model](https://www.w3.org/TR/rdf11-primer/#section-data-model) 通读一遍。经过一周的动手，现在读会顺很多 | 选读 | 10 分钟 |
| [Wikidata SPARQL 教程](https://www.wikidata.org/wiki/Wikidata:SPARQL_tutorial) | 前六天没读完的章节 | 选读 | 按需 |
| [An Introduction to Ontology Engineering](https://people.cs.uct.ac.za/~mkeet/OEbook/)（Maria Keet） | 第 1 章里讲"好本体和坏本体"的部分，对照自己的 v0.1 | 选读 | 10 分钟 |

## 练习

### 第 1 步：按清单整理出 v0.1（约 20 分钟）

按上面"v0.1 的整理清单"逐条检查并修改。改完后重跑解析和 5 个能力问题：

```bash
python parse.py shop.ttl | head -1
python parse.py shop-data.ttl | head -1
for q in queries/cq-0*.rq; do echo "== $q"; python run_query.py "$q" shop.ttl shop-data.ttl; done
```

前两条命令有时会多打印两行 `BrokenPipeError`。这是 `head` 提前关掉管道造成的，不影响结果。

清单之外还有两条，也照着来（和页末"当天产出"的合格标准是同一套）：

- `shop.ttl` 里类不少于 8 个。
- 每个类（或它的上级类）有一个名字以 `Id` 结尾的属性。

### 第 2 步：小测验 1（约 25 分钟）

共 10 题，每题 10 分，满分 100。闭卷做：不看前几天的课文，但可以用工作目录里的工具跑代码验证。把答案写进 `quiz-1-answers.md`，按题号排列。答案和评分标准在我这里，你交卷后我来批改。

10 题都要作答，得分不低于 70 分才算合格，部分正确按标准给部分分（和页末"当天产出"的合格标准是同一条）。

第 3、6、7、8 题用到同一份数据，文件是 [examples/quiz/quiz1-data.ttl](examples/quiz/quiz1-data.ttl)，内容如下：

```turtle
@prefix shop: <https://example.org/shop#> .

shop:o1 a shop:Order ;
    shop:placedBy shop:c1 ;
    shop:contains shop:p1 , shop:p2 , shop:p3 ;
    shop:total 120.50 .

shop:o2 a shop:Order ;
    shop:placedBy shop:c2 ;
    shop:total 80.00 .

shop:c1 shop:customerName "Ann" .
shop:c2 shop:customerName "Bob" ;
    shop:email "bob@example.com" .
shop:c3 shop:customerName "Cy" .
```

**第 1 题（概念）** 下面哪一项最准确地说出了本体和数据库 schema 的区别？只选一项。

- (a) 本体用图存储，schema 用表存储。
- (b) 本体描述业务概念的含义、关系和规则，和数据怎么存无关；schema 描述数据怎么存。
- (c) 本体是 schema 的新版本，功能更多。
- (d) 本体只能描述层级关系，schema 可以描述任意关系。

**第 2 题（建模）** 把下面 6 个词各归入一类：类、实例、数据属性、关系。

`Customer`、`c001`、`placedBy`、`total`、`DigitalProduct`、`returnWindowDays`

**第 3 题（Turtle）** 上面那份数据一共有多少条三元组？写出总数，并写出 `shop:o1` 那一段有几条。

**第 4 题（Turtle）** 下面这段 Turtle 有两处语法错误。指出是哪两处，并写出改正后的版本。

```turtle
@prefix shop: <https://example.org/shop#> .

shop:c9 a shop:Customer ;
    shop:customerName 王芳 ;
    shop:email "wang@example.com"

shop:o9 a shop:Order ;
    shop:placedBy shop:c9 .
```

**第 5 题（RDFS）** 已知 schema 里有：

```turtle
shop:paysFor rdfs:domain shop:Payment ;
             rdfs:range  shop:Order .
```

数据里有一条 `shop:x shop:paysFor shop:y .`。(1) RDFS 推理会得出哪两条新三元组？(2) 假如数据里另外写着 `shop:y a shop:Customer`，推理机会报错吗？说明理由。

**第 6 题（SPARQL）** 下面的查询对那份数据返回几行？写出每一行的内容。

```sparql
PREFIX shop: <https://example.org/shop#>
SELECT ?name ?total
WHERE {
  ?o shop:placedBy ?c ;
     shop:total ?total .
  ?c shop:customerName ?name .
  FILTER (?total > 100)
}
```

**第 7 题（SPARQL）** 下面两个查询对那份数据各返回几行？用一句话解释行数为什么不同。

```sparql
# 查询 A
PREFIX shop: <https://example.org/shop#>
SELECT ?name ?email
WHERE { ?c shop:customerName ?name ; shop:email ?email . }
```

```sparql
# 查询 B
PREFIX shop: <https://example.org/shop#>
SELECT ?name ?email
WHERE { ?c shop:customerName ?name . OPTIONAL { ?c shop:email ?email } }
```

**第 8 题（SPARQL，动手）** 对那份数据写一个查询：列出每位客户的姓名和他下的订单数，**没下过单的客户也要列出来，订单数记 0**。交查询文本和运行结果。

**第 9 题（SPARQL）** 解释属性路径 `a/rdfs:subClassOf*` 每一段的意思。再说明：为什么查"所有商品"时要用它，不能只写 `?p a shop:Product`？

**第 10 题（能力问题）** 下面 4 个问题里，哪些是合格的能力问题？对不合格的，各用一句话说明原因。

- (a) 哪些订单已经付款但还没发货？
- (b) 退货流程设计得合理吗？
- (c) 每种付款方式各收了多少钱？
- (d) 客户表要不要加索引？

### 选做：给下周留三个问题（约 15 分钟）

在 `quiz-1-answers.md` 末尾写三个你现在还没想明白的问题，例如"等价类和子类有什么不同""规则到底该写在哪"。第二周学到相关内容时回来看，看能不能自己回答。

## 当天产出

**交两样东西：小测验答卷 `quiz-1-answers.md`，和整理后的本体 v0.1（`shop.ttl`、`shop-data.ttl`、`queries/cq-01.rq` 到 `cq-05.rq`）。**

合格标准（全部满足才算合格）：

1. 小测验 10 题都作答了，得分不低于 70 分（评分标准见我手里的答案文件，每题 10 分，部分正确按标准给部分分）。
2. `shop.ttl` 和 `shop-data.ttl` 都能解析，`shop.ttl` 第一行有 `v0.1` 字样的注释。
3. `shop.ttl` 里类不少于 8 个，每个都有 `rdfs:label` 和 `rdfs:comment`；每个属性都有 `rdfs:domain`、`rdfs:range`、`rdfs:comment`。
4. 每个类（或它的上级类）有一个名字以 `Id` 结尾的属性。
5. `shop.ttl` 里没有实例（没有任何东西的类型是你自己定义的类）。
6. 5 个能力问题查询全部能跑，结果和各自文件里写的"预期结果"一致。

低于 70 分不要紧：我会告诉你哪几题错了、对应哪一天的内容，补看之后重做错题即可。

## 自测题

小测验之外，再用三道题检查今天的"串联"有没有做到。

**1. 用你自己的话说：`cq.md`、`terms.md`、`shop.ttl`、`shop-data.ttl`、`queries/cq-*.rq` 这五样东西之间是什么关系？**

<details>
<summary>答案</summary>

能力问题（`cq.md`）决定本体要覆盖什么；从问题里提炼出术语表（`terms.md`）；术语表写成形式化的本体（`shop.ttl`）；按本体组织的实例数据放在 `shop-data.ttl`；最后把能力问题写成查询（`queries/cq-*.rq`），对本体加数据跑，结果正确就说明本体建对了。是一个从需求到验收的闭环。

</details>

**2. 为什么 v0.1 要求 `shop.ttl` 里没有实例？**

<details>
<summary>答案</summary>

本体描述概念，不是数据。分开之后，本体可以单独复用、单独交给别人或上传到 AWS Context，数据可以随时替换。

</details>

**3. 下周要学 OWL 和 SHACL。根据这一周的经验，你觉得"一个订单有且只有一位下单客户"这条规则，RDFS 能表达吗？**

<details>
<summary>答案</summary>

不能。RDFS 只有类、子类、domain、range 这几样，没有"有且只有一个"这种数量上的表达，也没有校验。OWL 可以表达这条规则的含义并据此推理（第 8、9 天），SHACL 可以用它来检查数据（第 10 天）。

</details>
