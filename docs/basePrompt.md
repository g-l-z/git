\# 智能数据瞭望与智能问数系统 项目基础信息提示

\## 1、项目概述

\- 本项目是基于B/S架构的Web应用，采用Tornado Web MVC架构开发。

\- 项目目标：打造由AI大模型驱动的\*\*智能数据瞭望与智能问数系统\*\*。

\- 现有基础：已完成登录、登出基础功能，落地`controllers-models-db`整套MVC底层框架。



\## 2、项目技术栈

\### 后端

\- Python版本：`python3.11.9`，通过`python -m venv venv`创建虚拟环境，全项目在虚拟环境内开发。

\- Web框架：`tornado 6.5.6`

\- 数据库：`SQLite3`



\### 前端

\- 基础技术：`HTML5 + CSS3 + JavaScript`

\- UI/图表组件（均需手动下载、解压后本地化部署至项目static目录）：

&#x20; - ECharts（图表组件，按需下载部署）

&#x20; - FontAwesome（图标库）

&#x20; - Bootstrap（样式框架）

&#x20; - LayUI（前端UI框架）



\## 3、项目框架设计（MVC三层架构）

1\. \*\*Model层（models）\*\*

负责数据存取与业务数据逻辑，依托SQLite3做数据库交互；统一使用`XXXRepository`类（例：`UserRepository`）封装数据表CRUD操作。

2\. \*\*Controller层（controllers）\*\*

接收HTTP请求、调度Model与视图，Tornado中以`XXXHandler`请求处理器实现（例：`LoginHandler、logoutHandler`）。

3\. \*\*View层\*\*

使用Tornado原生模板引擎渲染页面，依托html/css/js编写页面，示例：`base.html、login.html、admin.html`。



\## 4、目录结构说明

项目目录树与注释参考同目录下`framework.txt`文档。



\## 5、项目开发约束

1\. 全部开发工作必须严格遵循本文档技术规范与架构要求。

2\. `/docs`目录：存放项目说明、开发提示、需求文档，开发过程持续更新维护。

3\. `/test`目录：所有单元测试、调试脚本统一存放于此，禁止在项目其他目录新建测试代码。

