# 券商晨报爬虫

自动爬取东方财富券商晨报并生成汇总分析报告。

## 安装

```bash
# 复制到 OpenClaw skills 目录
cp -r broker-report-crawler ~/.openclaw/workspace/skills/

# 创建输出目录
mkdir -p ~/.openclaw/workspace-intelligence/{memory,logs}
```

## 使用

### 手动执行
```bash
python3 ~/.openclaw/workspace/skills/broker-report-crawler/scripts/fetch_broker_report.py
```

### 定时任务
```bash
# 编辑 crontab
crontab -e

# 添加（工作日 9:00 执行）
0 9 * * 1-5 python3 ~/.openclaw/workspace/skills/broker-report-crawler/scripts/fetch_broker_report.py
```

## 输出

- `~/.openclaw/workspace-intelligence/memory/broker_report_YYYYMMDD.md` - 分析报告
- `~/.openclaw/workspace-intelligence/memory/broker_report_YYYYMMDD.json` - 原始数据

## 依赖

- Python 3.7+
- curl

## 功能

- ✅ 自动爬取当日所有券商晨报
- ✅ 提取完整正文内容
- ✅ 关键词频率分析
- ✅ 市场情绪判断
- ✅ 行业推荐提取
- ✅ 生成综合报告
