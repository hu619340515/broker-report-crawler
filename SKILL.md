---
name: broker-report-crawler
description: 自动爬取东方财富券商晨报并生成汇总分析报告。支持定时任务每日自动执行，提取完整研报内容、关键词分析、情绪判断、行业推荐。
read_when:
  - 需要获取券商研报
  - 需要分析市场共识
  - 需要每日盘前情报
metadata:
  version: 1.0.0
  author: OpenClaw
  requirements:
    - curl
    - python3
---

# 券商晨报爬虫 Skill

自动爬取东方财富券商晨报，提取详细内容并生成汇总分析报告。

## 功能特性

- ✅ 自动爬取当日所有券商晨报
- ✅ 提取每篇报告完整正文内容（通过 zwinfo 变量）
- ✅ 关键词频率分析
- ✅ 市场情绪判断（偏多/偏空/中性）
- ✅ 行业推荐方向提取
- ✅ 生成综合分析报告（Markdown + JSON）
- ✅ 支持定时任务自动执行

## 快速开始

### 1. 手动执行

```bash
python3 scripts/fetch_broker_report.py
```

输出文件：
- `memory/broker_report_YYYYMMDD.md` - 分析报告
- `memory/broker_report_YYYYMMDD.json` - 原始数据

### 2. 配置定时任务

```bash
# 添加到 crontab，工作日 9:00 执行
0 9 * * 1-5 cd ~/.openclaw/workspace && python3 skills/broker-report-crawler/scripts/fetch_broker_report.py
```

### 3. 查看报告

```bash
cat memory/broker_report_YYYYMMDD.md
```

## 技术原理

### 数据来源
- 东方财富数据中心：https://data.eastmoney.com/report/brokerreport.jshtml

### 提取方案
1. 访问列表页获取所有报告元数据（标题、作者、机构、encodeUrl）
2. 遍历每篇报告，访问详情页
3. 提取页面内嵌的 `zwinfo` JavaScript 变量
4. 解析 JSON 获取完整正文内容

### 数据结构
```javascript
var zwinfo = {
  "notice_title": "报告标题",
  "notice_content": "完整正文内容",
  "notice_date": "发布日期",
  "source_sample_name": "机构名称",
  "researcher": "研究员",
  "attach_url": "PDF下载链接",
  "rating": "评级"
}
```

## 报告内容

生成的报告包含：

1. **市场情绪总览**
   - 整体情绪判断（偏多/偏空/中性）
   - 情绪分布统计
   - 高频关键词词云

2. **重点券商观点**
   - 每篇报告核心观点摘要
   - 机构、研究员信息
   - PDF 下载链接

3. **行业推荐汇总**
   - 共识推荐方向
   - 板块热度排名

4. **核心观点提炼**
   - 市场共识总结
   - 多空分歧点
   - 与自有策略对比框架

5. **操作 Checklist**
   - 每日执行清单
   - 风险提示

## 配置选项

编辑脚本中的配置变量：

```python
# 输出目录
BASE_DIR = Path("~/.openclaw/workspace-intelligence")

# 获取报告数量限制（默认20篇）
MAX_REPORTS = 20

# 关键词列表（用于分析）
KEYWORDS = ["回升", "震荡", "布局", "AI", "算力", "半导体", "油气", "业绩"]
```

## 依赖

- Python 3.7+
- curl
- 标准库：json, re, subprocess, datetime, pathlib

## 使用示例

### 手动执行并查看
```bash
python3 scripts/fetch_broker_report.py
cat ~/.openclaw/workspace-intelligence/memory/broker_report_$(date +%Y%m%d).md
```

### 在 Agent 中调用
```python
# 执行爬取
subprocess.run(["python3", "skills/broker-report-crawler/scripts/fetch_broker_report.py"])

# 读取报告
with open("memory/broker_report_20260319.md") as f:
    report = f.read()
```

### 设置定时任务
```bash
# 编辑 crontab
crontab -e

# 添加行（工作日 9:00 执行）
0 9 * * 1-5 python3 ~/.openclaw/workspace/skills/broker-report-crawler/scripts/fetch_broker_report.py
```

## 故障排查

### 获取不到数据
- 检查网络连接：`curl -I https://data.eastmoney.com`
- 检查页面结构是否变更
- 查看日志：`cat logs/broker_report_YYYYMMDD.log`

### JSON 解析失败
- 可能是东方财富页面结构变更
- 检查 zwinfo 变量名是否变化
- 更新正则表达式匹配模式

### 内容不完整
- 部分报告可能没有正文内容（仅标题）
- 检查 PDF 链接是否可下载

## 更新日志

### v1.0.0 (2026-03-19)
- 初始版本
- 支持完整正文提取
- 支持关键词分析
- 支持情绪判断
- 支持定时任务

## 许可证

MIT License

## 作者

OpenClaw Community

---
**注意**：本 Skill 仅供学习研究使用，请遵守东方财富网站使用条款和相关法律法规。