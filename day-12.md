# 第 12 天：AWS Context 入门

- 第 12 天 / 共 14 天
- 预计用时：核心约 60 分钟（主题 20 分钟，阅读 10 分钟，练习 25 分钟，自测 5 分钟）；选做另加 20 分钟

> **开始前必读：费用和清理**
>
> - **会产生费用的步骤**：练习"路径 A"的第 2 步（创建样例 Agent Context）和第 4 步（提问）。官方文档写明：样例会在你的账号里创建一个 Amazon Bedrock 托管知识库、两个连接、一个 Agent Context，以及它们用到的 S3 桶、AWS Glue 数据库和 IAM 角色，**删除之前一直计费**（[Prerequisites](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-prerequisites.html)）。提问会消耗 agent-unit（[定价页](https://aws.amazon.com/data/context/pricing/)）。
> - **花多少钱**：定价页给的单价是每个 agent-unit 0.04 美元、图存储每 GB 每月 5 美元，并提到试用额度 3,750 个 agent-unit（头 30 天内）。样例每天具体花多少、Bedrock 知识库和 S3 另收多少：官方页面没有给出合计数字，**不确定**。动手前请自己看一眼[定价页](https://aws.amazon.com/data/context/pricing/)，做完后到账单里核对。
> - **定价页上能确定的几点**（2026-12-17 重新核对）：试用额度用完，或者开通满 30 天，两者先到为止，之后按单价收费。图存储按小时计费；由受支持的 AWS 结构化数据服务建出的图，存储免费，其他来源按每 GB 每月 5 美元收。样例里来自知识库文档的那部分，按字面不属于免费的那一类。定价页举例说 3,750 个 agent-unit 大约够 2,700 次带答案生成的检索，按这个比例粗算，一次提问约 1.4 个 agent-unit，约 0.06 美元。这是按举例推算的，定价页同时写明实际用量取决于回答方式和工作量。
> - **怎么删除**：打开 AWS Context 控制台，左侧选 Agent context，选中 `agent-context-sample`，点 Delete 并确认（[Clean up](https://docs.aws.amazon.com/context/latest/userguide/gs-cleanup.html)）。文档只写了这一步。删除后 Bedrock 知识库、S3 桶、Glue 数据库、IAM 角色是否一并删掉：**不确定**，请到各自的控制台确认没有残留。样例建的两个连接是独立的资源，也到 AWS Context 控制台确认一下还在不在。命令行的写法见练习第 5 步。
> - **省钱的做法**：第 13 天不需要样例。可以今天做完就删，第 14 天再建一次（文档说创建通常只要几分钟）。
> - **不花钱的替代路径**：练习"路径 B"，只读文档、做笔记，不碰 AWS 账号。两条路径交的产出不同，都算完成。
> - **preview 提示**：AWS Context 已经正式可用（GA），但其中的 Ontologies 功能目前是 **preview**（[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)）。界面、限制、收费都可能变化。下面的步骤和官方文档不一致时，以官方文档为准。
> - 我（Bot）不会替你在账号里创建或删除任何东西。这些步骤由你自己决定做不做。

## 主题

以下关于 AWS Context 的说法都来自官方页面，每处附了链接。课程编写时没有在真实账号里操作过，没有验证的地方会标"不确定"。

### AWS Context 是做什么的

AWS Context 连接你已有的数据和知识（数据库、文档、应用），建一张图来描述业务：术语是什么意思、数字怎么算、适用哪些规则。agent 通过 MCP 工具或 API 查询它（[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)）。它不复制你的数据：建图用的是数据源的元数据（[Step 2: Explore the entities](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-entities.html)）。

这正是第 1 天说的"agent 需要本体"的场景，只是图、检索、权限这些都由托管服务来做。

### 四种核心资源

来源：[Key resources](https://docs.aws.amazon.com/context/latest/userguide/what-is-key-resources.html)。

| 资源 | 是什么 | 和这两周的关系 |
|---|---|---|
| Agent Context | agent 查询的对象。一张图，包含来自数据源的节点、本体的类型，以及服务自己推导出的节点。每个账号最多 20 个 | 相当于第 11 天的"知识图谱"，由服务托管 |
| 连接（Connection） | 把 Agent Context 接到一个数据源，提供元数据，查询时也通过它取数据 | 相当于"数据从哪来" |
| 本体（Ontology） | 定义业务领域的实体类型、属性和关系。可以自带，也可以让服务归纳 | 就是你的 `shop.ttl` |
| 审查策略（Curation policy） | 决定对图的每次改动是自动应用、等人审核，还是丢弃 | 第 14 天关联本体时会遇到 |

连接、本体、审查策略都是独立的资源，可以被多个 Agent Context 复用。

### 本体的六个组成部分，和你学过的东西一一对应

AWS Context 文档里对本体组成部分的描述（[What an ontology is](https://docs.aws.amazon.com/context/latest/userguide/ontology-what-and-why.html)），和第 1 天那张表是同一张。现在可以填上第三列了：

| 文档里的叫法 | 文档的解释 | 你在课程里用什么写 |
|---|---|---|
| Classes | 业务里有哪几种对象和概念 | `owl:Class`（第 8 天） |
| Properties | 类的特征，各有数据类型 | `owl:DatatypeProperty` 加 `rdfs:domain`、`rdfs:range`（第 4、8 天） |
| Relationships | 类之间有类型、有方向的连接，有起点类和终点类 | `owl:ObjectProperty` 加 `rdfs:domain`、`rdfs:range`（第 4、8 天） |
| Hierarchy | 更具体的类和属性 | `rdfs:subClassOf`（第 4 天） |
| Vocabulary | 每个术语的标签、别名和定义 | `rdfs:label`、`rdfs:comment`、`skos:altLabel`（第 4、11 天） |
| Rules | 类的每个成员都满足的条件 | SHACL 形状（第 10 天）、`owl:Restriction`（第 8 天） |

同一页还强调：本体不是数据，它描述概念，不含表里的行或文档的文字。这就是从第 4 天起把 `shop.ttl` 和 `shop-data.ttl` 分开的原因。

### 本体从哪来：三种办法

来源：[Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html)、[Built-in ontologies](https://docs.aws.amazon.com/context/latest/userguide/ontology-built-in.html)。

| 办法 | 说明 |
|---|---|
| 用内置本体 | AWS 维护三个：Data（数据资产：目录、库、表、列）、Enterprise（文档里提到的人、组织和工作）、Business Process（流程、任务、规则）。不能编辑、删除或下载 |
| 自带本体 | 上传自己维护的 OWL 本体（Turtle 文件）。检查通过就直接发布，没有草稿。**收尾项目走这条路** |
| 从文档归纳 | 给它政策、术语表之类的文档，它起草一份本体，你审核后发布 |

### 自定义本体在四个地方起作用

来源同上。

1. **归纳**（induction）：从文档起草本体。我们不用。
2. **文档抽取**（ingestion）：给知识库连接指定本体后，服务按本体的类去识别文档里的实体。文档写明：自定义本体只能用在知识库连接上；AWS Glue Data Catalog 这类目录连接固定用内置本体。
3. **导入 Agent Context**（import）：本体的类、属性、关系、层级、标签、规则变成图里的节点和边，术语可以被搜到。导入后，服务会提议把目录里的表链接到对应的类，文档称之为 **grounding**。第 14 天做的就是这一步。
4. **检索**（retrieval）：有人提问时，检索 agent 在图里找相关的部分。问题涉及本体里的术语时，它还会拿到这个术语的完整规则，以及它和其他术语的链接是什么意思。文档写明：你不需要自己查图，也不需要自己选本体术语。

第 4 点解释了为什么第 5、6 天学的 SPARQL 在 AWS Context 这边用不上：SPARQL 是你在本地验证本体的工具，到了云上，提问用自然语言。

### 样例里有什么

官方的入门样例是一家小网店（[Getting started](https://docs.aws.amazon.com/context/latest/userguide/getting-started.html)、[教程 1](https://docs.aws.amazon.com/context/latest/userguide/gs-tutorial-sample.html)）：

- 表：客户、订单、商品、付款、发货，放在 AWS Glue Data Catalog 里。
- 文档：一份店铺政策和一些客服聊天记录，放在 Amazon Bedrock 托管知识库里。
- 两个连接：目录连接用内置的 Data 本体，知识库连接用内置的 Enterprise 和 Business Process 本体（[Step 1](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-create.html)）。

我们的练习领域从第 1 天起就是照着它选的。但要注意：**样例表的完整表名、列名、取值，课程编写时没有看到**。你的本体里的名字和规则（例如"大额订单是 1000 元以上""退货期限 30 天"）是课程编的，不一定和样例的数据、政策一致。今天的练习会让你把样例的实际情况记下来，明天据此调整本体。

官方教程里零散提到的样例事实（2026-12-17 从文档里读到，没有在账号里看过）：

| 事实 | 出处 |
|---|---|
| Glue 数据库叫 `agent_context_sample_database`；两个连接叫 `agent-context-sample-data-catalog` 和 `agent-context-sample-managed-knowledgebase` | [Step 1](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-create.html) |
| 文档里点到名的表有 `orders`、`customers`、`payments`、`order_items` | [Step 2](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-entities.html)、[文档教程 Step 4](https://docs.aws.amazon.com/context/latest/userguide/gs-docs-both.html) |
| `orders` 表有 9 列；`orders` 和 `customers` 都有 `user_id` 列 | [MCP 教程 Step 4](https://docs.aws.amazon.com/context/latest/userguide/gs-mcp-inspect.html) |
| 金额的单位是美元；订单号形如 `#W2417020` | [Step 3](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-question.html)、[文档教程 Step 3](https://docs.aws.amazon.com/context/latest/userguide/gs-docs-question.html) |
| 店铺政策的文件是 `documents/store_policy.md`。它规定只有还在待处理（pending）的订单可以取消；从它抽出的流程里有"修改待处理订单"和"换货已送达订单" | [文档教程 Step 2](https://docs.aws.amazon.com/context/latest/userguide/gs-docs-entities.html)、[文档教程 Step 3](https://docs.aws.amazon.com/context/latest/userguide/gs-docs-question.html) |

订单表里表示状态和金额的列叫什么、状态有哪些取值、退货期限是几天、有没有"大额订单"这个说法：文档里没有，仍然**不确定**，要你在样例里看。

### 区域、状态和 agent 怎么接入

- **区域**：美国东部（弗吉尼亚北部）、美国西部（俄勒冈）、欧洲（爱尔兰）（[Supported Regions](https://docs.aws.amazon.com/context/latest/userguide/what-is-supported-regions.html)）。
- **状态**：服务本身正式可用；Ontologies、从 agent 反馈中学习等功能是 preview（[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)）。preview 功能是否需要单独申请开通：读到的文档没有提，**不确定**。2026-12-17 补充核对：用户指南里和本体有关的页面、命令行的帮助文本，都没有出现"申请开通"一类的说法；在核对用的账号里，只读的 `aws context list-ontologies` 在三个区域都能正常返回，没有报"未开通"一类的错误。这只说明那个账号的读取接口能用，创建本体会不会被拦，要到第 13 天在你自己的账号里实际上传才知道。
- **接入**：agent 通过 MCP 访问。AWS Context 运行一个远程 MCP server，本地客户端通过 `mcp-proxy-for-aws` 这个代理连接，代理用你的 AWS 凭证给请求签名。官方教程用 Claude Code 演示，并写明同样的配置适用于 Kiro 等其他 MCP 客户端（[MCP 教程](https://docs.aws.amazon.com/context/latest/userguide/gs-tutorial-mcp.html)）。控制台里的聊天用的是和 agent 相同的检索 API（[Step 3](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-question.html)），所以收尾项目在控制台里提问就够了。

## 阅读

| 资料 | 读哪里 | 必读/选读 | 用时 |
|---|---|---|---|
| [AWS Context 产品页](https://aws.amazon.com/cn/data/context/) | 通读，了解它自己怎么介绍自己 | 必读 | 3 分钟 |
| [What an ontology is and why it is separate from data sources](https://docs.aws.amazon.com/context/latest/userguide/ontology-what-and-why.html) | 全文 | 必读 | 4 分钟 |
| [Getting started with AWS Context](https://docs.aws.amazon.com/context/latest/userguide/getting-started.html) | 全文，再点进教程 1 的 [Prerequisites](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-prerequisites.html) | 必读 | 3 分钟 |
| [Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html) | 全文 | 选读 | 5 分钟 |
| [Key resources](https://docs.aws.amazon.com/context/latest/userguide/what-is-key-resources.html) 和 [Built-in ontologies](https://docs.aws.amazon.com/context/latest/userguide/ontology-built-in.html) | 全文 | 选读 | 8 分钟 |
| [定价页](https://aws.amazon.com/data/context/pricing/) | 走路径 A 之前看 | 走路径 A 时必读 | 3 分钟 |

## 练习

两条路径选一条。路径 A 会花钱，先读文件开头的提示。

### 路径 A：在自己的账号里建样例并提问

#### 第 1 步：确认前置条件（约 3 分钟）

按 [Prerequisites](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-prerequisites.html) 检查：

- 你的身份有权限创建 AWS Context 资源、Amazon Bedrock 托管知识库、AWS Glue 数据库、S3 桶和 IAM 角色。
- 账号里的 Agent Context 少于 20 个。满了的话，创建样例时会停下并提示 **You've reached the context graph quota**。
- 在三个支持的区域之一操作。记下你选的区域，后面几天都用它。

#### 第 2 步：创建样例（约 8 分钟，其中大部分是等待）【会产生费用】

按 [Step 1: Create the sample Agent Context](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-create.html)：

1. 打开 AWS Context 控制台，左侧导航选 **Overview**。
2. 在 **Quick create** 下的 **Try agent context with sample data** 里，点 **Create context with sample data**。
3. 等状态从 **Creating** 变成 **Active**。文档说通常要几分钟。

记下创建时间，方便之后对账单。

#### 第 3 步：看它建出了什么（约 6 分钟）

按 [Step 2: Explore the entities](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-entities.html)，在 `agent-context-sample` 页面打开 **Entities** 标签页：

1. 搜 `orders`，点开类型是 **Table** 的那个实体，展开 **Relationships**，看它有哪些列。
2. 对 `customers` 以及商品、付款、发货对应的表做同样的事。
3. 找一找类型是术语（文档提到有 **Pending order** 这样的 glossary term）的实体，看它的说明。

把看到的记进 `d12-notes.md`：每张表的表名，订单表里表示**状态**和**金额**的列名，状态有哪些取值（如果看得到）。这些是明天调整本体的依据。

在 `d12-notes.md` 里写明你走的是路径 A（和页末"当天产出"的合格标准是同一条）。

#### 第 4 步：问第一个问题（约 4 分钟）【消耗 agent-unit】

按 [Step 3: Ask your first question](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-question.html)：点 **Chat with context**，打开 **Details**，输入：

```
How many orders are still pending, and what are they worth in total?
```

文档给出的参考答案是 423 个待处理订单，合计 727,580.50 美元。把你得到的回答，以及步骤里显示的 SQL，贴进 `d12-notes.md`。

留意它是怎么判断"pending"的。这和你本体里 `PendingOrder` 的定义是一回事吗？

#### 第 5 步：决定留还是删（约 1 分钟）

留到第 14 天，就继续计费。现在删，第 14 天要重建。删除步骤见文件开头。把你的决定写进 `d12-notes.md`。

路径 A 也要在 `d12-notes.md` 里完成下面"当天产出"要求的第 1、2 部分，和路径 B 一样。

控制台是主路径。创建样例只能在控制台做，命令行的帮助里没有对应的命令。查看和删除可以用命令行，下面的命令是 2026-12-17 照 AWS 命令行 2.44.2 的帮助文本（`aws context <命令> help`）写的，**这些命令没有实际执行过**。先运行 `aws context help`，报 `Found invalid choice` 说明命令行版本太旧。把 `us-east-1` 换成你的区域。

```bash
# 只读：列出账号里的 Agent Context，找到样例的 ID（以 ac- 开头）
aws context list-agent-contexts --region us-east-1

# 只读：看样例的状态。帮助列出的取值是 CREATING、ACTIVE、UPDATING、DELETING、FAILED
aws context get-agent-context --region us-east-1 --agent-context-id <Agent Context 的 ID>

# 删除样例。帮助写明删除是异步的。删除不能撤销，运行前核对 ID
aws context delete-agent-context --region us-east-1 --agent-context-id <Agent Context 的 ID>

# 只读：删除后看样例建的两个连接还在不在
aws context list-connections --region us-east-1
```

### 路径 B：不花钱，只读文档做笔记

约 25 分钟。不需要 AWS 账号。

1. 读"阅读"里的三篇必读。
2. 读 [Step 2: Explore the entities](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-entities.html) 和 [Step 3: Ask your first question](https://docs.aws.amazon.com/context/latest/userguide/gs-sample-question.html)，不操作，只看它描述的界面和结果。
3. 在 `d12-notes.md` 里完成下面"当天产出"要求的第 1、2 部分。

在 `d12-notes.md` 里写明你走的是路径 B（和页末"当天产出"的合格标准是同一条）。

### 选做：通过 MCP 从 Kiro 提问（约 20 分钟，仅路径 A）

按 [MCP 教程](https://docs.aws.amazon.com/context/latest/userguide/gs-tutorial-mcp.html)。前置条件见 [Prerequisites](https://docs.aws.amazon.com/context/latest/userguide/gs-mcp-prerequisites.html)：样例处于 Active、一个 MCP 客户端、`uv`（[安装说明](https://docs.astral.sh/uv/getting-started/installation/)）、带查询权限的 AWS 凭证。在控制台样例的 **Integration** 标签页可以复制现成的 MCP 配置（[Step 1](https://docs.aws.amazon.com/context/latest/userguide/gs-mcp-details.html)），形如：

```json
{
  "mcpServers": {
    "agent-context": {
      "command": "uvx",
      "args": [
        "mcp-proxy-for-aws",
        "https://context-mcp.us-east-1.api.aws/mcp",
        "--service", "context-mcp",
        "--region", "us-east-1"
      ],
      "env": {
        "AWS_PROFILE": "default",
        "AWS_REGION": "us-east-1"
      }
    }
  }
}
```

文档的演示用的是 Claude Code。Kiro 里怎么配，另一页官方文档写了（[Connect an MCP client](https://docs.aws.amazon.com/context/latest/userguide/connect-an-mcp-client.html)，2026-12-17 核对，课程没有实测）：

- 把 `mcpServers` 这一段加进 Kiro 的 MCP 配置文件 `~/.kiro/settings/mcp.json`。`AWS_PROFILE` 填放着你凭证的那个 profile，或者删掉这一行用默认的凭证。
- 每次调用工具都要带上 Agent Context 的 ID（`agentContextId`，以 `ac-` 开头）。在提问里写明，或者写进 agent 的固定指令里。
- 那一页给的配置和上面的略有不同：包名写的是 `mcp-proxy-for-aws-cli@latest`，另加了 `--read-timeout 310` 和 `--tool-timeout 360` 两个参数。两页官方文档在这里不一致，哪个对课程没有实测，**不确定**；以控制台 **Integration** 标签页里预填好的那份为准。
- 还需要 `uv` 和 Python 3.11 或更新。权限不够时，报错出现在第一次调用工具时，不在连接时。

做完后记得把这个 MCP server 从客户端里移除。

## 当天产出

**交一个文件 `d12-notes.md`。** 路径 A 交三个部分，路径 B 交前两个部分。

**第 1 部分：对应表。** 一张 6 行的表，列出 AWS Context 文档里本体的六个组成部分。每行写：文档里的叫法、你在课程里用哪个 RDFS/OWL/SHACL/SKOS 的词来写它、从你自己的 `shop.ttl` 或 `shop-shapes.ttl` 里抄一行真实的例子。

**第 2 部分：三个问答。** 用自己的话回答：

1. 自定义本体可以用在哪种连接上做文档抽取？目录连接（例如 Glue Data Catalog）用的是什么本体？
2. 本体导入 Agent Context 之后，服务会提议做什么？这件事叫什么？
3. 向 AWS Context 提问时，需要自己写图查询吗？第 5、6 天学的 SPARQL 在收尾项目里用在哪？

**第 3 部分（仅路径 A）：样例记录。** 样例里的表名；订单表里表示状态和金额的列名；第一个问题得到的回答和它用的 SQL；你决定保留还是删除样例。

合格标准（全部满足才算合格）：

1. 第 1 部分有 6 行，六个组成部分齐全（Classes、Properties、Relationships、Hierarchy、Vocabulary、Rules）。每行对应的词是对的：类对 `owl:Class`；属性对 `owl:DatatypeProperty`；关系对 `owl:ObjectProperty`；层级对 `rdfs:subClassOf`；词汇对 `rdfs:label`、`rdfs:comment` 或 `skos:altLabel`；规则对 SHACL 形状或 `owl:Restriction`。
2. 第 1 部分每行的例子确实能在你交过的文件里找到。
3. 第 2 部分三个回答和官方文档一致：(1) 只能用在知识库连接上，目录连接用内置的 Data 本体；(2) 提议把目录里的表链接到对应的类，叫 grounding；(3) 不需要，SPARQL 只用于本地验证。
4. 路径 A：第 3 部分列出了至少 3 张表的名字、订单表的两个列名，贴了回答原文，并写明了保留还是删除。
5. 文件里写明你走的是路径 A 还是路径 B。

## 自测题

**1. Agent Context 是由哪三种可复用的资源搭起来的？**

<details>
<summary>答案</summary>

连接（Connections）、本体（Ontologies）、审查策略（Curation policies）。来源：[Key resources](https://docs.aws.amazon.com/context/latest/userguide/what-is-key-resources.html)。

</details>

**2. 得到一个本体有哪三种办法？收尾项目用哪一种？**

<details>
<summary>答案</summary>

用内置本体、自带本体、从文档归纳。收尾项目用"自带本体"：上传自己写的 Turtle 文件。来源：[Entry points at a glance](https://docs.aws.amazon.com/context/latest/userguide/ontology-entry-points.html)。

</details>

**3. AWS Context 里 Ontologies 功能现在是什么状态？这对你做练习意味着什么？**

<details>
<summary>答案</summary>

preview。界面、限制和收费都可能变，课程里的步骤可能和你看到的不完全一样，遇到不一致以官方文档为准。来源：[GA 公告](https://aws.amazon.com/about-aws/whats-new/2026/12/aws-context-is-now-generally-available/)。

</details>

**4. 文档说"本体不是数据"。这对应课程里的哪个做法？**

<details>
<summary>答案</summary>

从第 4 天起把本体（`shop.ttl`）和实例数据（`shop-data.ttl`）分成两个文件。上传给 AWS Context 的只有本体。

</details>

**5. 样例做完不删会怎样？怎么删？**

<details>
<summary>答案</summary>

会一直计费。删除办法：AWS Context 控制台，左侧 Agent context，选中 `agent-context-sample`，Delete 并确认。来源：[Clean up](https://docs.aws.amazon.com/context/latest/userguide/gs-cleanup.html)。删完最好再到 Bedrock、S3、Glue、IAM 的控制台确认没有残留。

</details>
