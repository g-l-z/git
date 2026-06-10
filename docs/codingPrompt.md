## 任务一

1. 学习并理解现有项目框架、代码结构、编写风格、编码规范、注释规范、命名规范。

2. `docs`目录存放项目开发指导文档，开发全过程持续维护更新该目录文档。

3. 完整学习项目全部内容后，输出一份学习小结，确认无误后启动项目各模块代码开发。

## 任务二：后端-管理侧功能模块开发
### 一、开发内容
1. **后台登录页**
- 布局：响应式沉浸式自适应布局，企业简约管理系统风格
- 账号：默认管理员 `admin / admin123`
- 开发依据：参照UI效果图实现页面

2. **后台主页**
- 仅预留页面框架，本期不编写业务代码，全模块完工后统一开发

3. **用户管理模块**
- 基础功能：新增、删除、修改、分页查询
- 分页规则：每页固定展示20条数据

### 二、开发约束
1. 页面框架：基于LayUI搭建经典布局（左侧菜单栏 + 右侧内容区）
2. 参考文档
    - LayUI官网文档：https://layui.dev/docs/2/
    - LayUI图标库：https://layui.dev/docs/2/icon/
3. 图标规范：优先选用LayUI内置图标


## 任务2.1
### 代码检查与问题修复
- 后台管理界面配色：参照LayUI官方配色规范调整页面色彩，参考文档：https://layui.dev/docs/2/color/
- 后台布局结构：后台框体布局参考LayUI布局文档：https://layui.dev/docs/2/layout/
- 用户管理：完善用户列表及配套业务功能


## 任务三：后端-管理侧剩余功能模块开发
### 开发内容
1. **功能管理**
实现菜单功能模块化，支持全系统功能模块的动态管理。
2. **角色管理**
- 预置两种角色：超级管理员、普通用户
- 角色操作：支持自定义角色新增、删除；`admin超级管理员角色禁止修改、删除`
- 交互形式：采用二级联动实现页面交互
3. **权限管理**
维护「角色-功能」映射权限关系，实现权限的增删改查；页面交互使用二级联动。

### 开发限制
- 需沿用前置任务的代码规范与页面实现标准，保持项目开发风格统一。

## 任务3.1
### 代码排查与BUG修复
- 查看控制台运行日志，修复角色管理、权限管理模块故障，保证两个模块功能正常可用。

## 任务3.2
### 代码与功能优化
- 用户管理新增**用户角色分配**功能：
  1. 用户绑定角色后，页面访问受已分配角色的权限约束；
  2. 超级管理员账号不可被修改角色配置。

## 任务3.3
### 问题整改优化
1. **权限管理问题**：修复权限勾选保存异常，解决选中部分功能保存后，再次打开角色自动全选所有功能的BUG。
2. **角色管理优化**：移除角色管理页面内多余的功能配置项，拆分角色、权限配置页面。





## 任务四：后端-管理侧「模型引擎」模块开发
### 一、页面规范
1. 布局样式：采用**橱窗卡片列表**页面风格，独立于项目原有LayUI企业风，整体为大模型炫酷科技视觉风格。
2. 分页规则：列表一行三列布局，每页展示6条数据。

### 二、功能需求
1. 基础CRUD：实现模型引擎配置的新增、删除、修改、查询。
2. 接口配置：可视化配置兼容OpenAI规范格式的大模型接口参数（api-key、base-url、模型名称）。
3. Token统计：接入可视化Token用量统计。
4. 模型测试：单模型独立对话调试功能，在线测试接口连通性。
5. 默认模型：支持标记默认模型，系统调用大模型时优先选用默认配置。
6. 流式输出：接口响应采用SSE流式返回数据。

### 三、参考调用示例
```python
from openai import OpenAI
client = OpenAI(
    api_key="YOUR_API_KEY",
    base_url="https://aigc-api.aitoolcore.com/api/v1"
)
response = client.chat.completions.create(
    model="deepseek-v3.2",
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
# 参考密钥：API_KEY = "sk-aigc-cbbc3e91219cf6f169312c44eefd7bb2ff62266f"





## 任务五：后端-管理侧「瞭望管理」模块开发
### 模块说明
瞭望管理为**大模型+AI智能数据采集模块**，包含数据源配置、数据采集全功能，核心为瞭望源管理。

### 瞭望源管理功能
可视化动态规则配置，支持瞭望数据源的**新增/删除/修改/查询**，基准数据源：百度新闻。
#### 1、采集入口URL
1. 首页链接：
`https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={关键词}`
2. 分页链接：
`https://www.baidu.com/s?rtt=1&bsst=1&cl=2&tn=news&rsv_dl=ns_pc&word={关键词}&pn={分页步进}`
> 分页规则：pn=0 第1页、pn=10第2页、pn=20第3页，步长固定10

#### 2、采集配置项
需配置采集请求Request Header信息
’‘’
GET /s?ie=UTF-8&wd=%E8%A5%BF%E5%8D%8E%E5%A4%A7%E5%AD%A6 HTTP/1.1
Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,/;q=0.8,application/signed-exchange;v=b3;q=0.7
Accept-Encoding: gzip, deflate, br, zstd
Accept-Language: zh-CN,zh;q=0.9
Cache-Control: max-age=0
Connection: keep-alive
Cookie: PSTM=1746104366; BIDUPSID=8D6488FF7BE5D129AE4295906192949E; BAIDUID=A33BB7E37BB361575588E19B2CFCF2C4:FG=1; MCITY=-75%3A; BDUSS=hvdmpsc1FMSGh6ZmdGWVJoaFVObmYwcDh6cWdKSHd2RmhlR2JVRDhhbFFIVWxwSVFBQUFBJCQAAAAAAQAAAAEAAAAa1waBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCQIWlQkCFpOD; BDUSS_BFESS=hvdmpsc1FMSGh6ZmdGWVJoaFVObmYwcDh6cWdKSHd2RmhlR2JVRDhhbFFIVWxwSVFBQUFBJCQAAAAAAQAAAAEAAAAa1waBAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAFCQIWlQkCFpOD; BAIDUID_BFESS=A33BB7E37BB361575588E19B2CFCF2C4:FG=1; channel=baidusearch; ZFY=rT4KXY0ZgCqCsEiyhZz3T7QCXsAMfS161QcHOLGyjLQ:C; BD_UPN=12314753; COOKIE_SESSION=2552088_2_10_9_4_3_1_0_9_3_0_4_9469626_545438_0_0_1764209451_1761927925_1780282897%7C9%234133239_19_1765515724%7C9; baikeVisitId=4a681e8b-58a9-4089-8074-888319da7a68; H_PS_PSSID=67862_68165_69008_69205_69296_69592_69784_69768_69795_69961_70005_70037_70100_70162_70250_70427_70411_70458_70479_70447_70622_70799_70804_70839_70548_70545_70550_70492_70910_70917_70952_70963; delPer=0; BD_CK_SAM=1; PSINO=6; sugstore=0; SMARTINPUT=%5Bobject%20Object%5D; H_PS_645EC=0655JJ2f6PVJtEh6fKcOiNr%2FMy%2BL210f7vCwilTkvNJNpN%2FfHQwktERQ8Bk; BA_HECTOR=ak2124agagal012k252k2ga184052g1l2366l28; BDORZ=B490B5EBF6F3CD402E515D22BCDA1598; H_WISE_SIDS=67862_68165_69008_69205_69296_69592_69784_69768_69795_69961_70005_70037_70100_70162_70250_70427_70411_70458_70479_70447_70622_70799_70804_70839_70548_70545_70550_70492_70910_70917_70952
Host: www.baidu.com
Referer: https://www.baidu.com/
Sec-Fetch-Dest: document
Sec-Fetch-Mode: navigate
Sec-Fetch-Site: same-origin
Sec-Fetch-User: ?1
Upgrade-Insecure-Requests: 1
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36
sec-ch-ua: "Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"
sec-ch-ua-mobile: ?0
sec-ch-ua-platform: "Windows"
‘’‘
### 1、公共模块前置
基于现有采集源，封装一套可动态入参的通用采集接口模块，预留接口用于后续批量采集调用。

### 2、瞭望采集
1. **页面风格**：仿搜索引擎布局，独立炫酷UI，不沿用LayUI样式，交互简洁。
2. **页面布局**
    - 顶部：搜索输入框；
    - 输入框下方：开关样式组件，动态勾选启用对应采集源；
    - 采集源面板内：配置单次采集条数、采集页数（参数和采集URL参数联动）；
    - 参数区下方：橱窗列表渲染采集结果，**一行3列排版**。
3. **数据操作**：列表支持多选/全选，勾选后可批量入库保存至数据库。

### 3、数据仓库
1. 存储规则：瞭望采集的数据存入数据仓库对应数据表；
2. 分页：列表分页，每页20条；
3. 已有功能：单条删除、批量删除；
4. 预留：AI深度采集功能，延后单独开发。

