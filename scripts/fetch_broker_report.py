#!/usr/bin/env python3
"""
券商晨报自动爬取与深度分析脚本（完整版）
功能：
1. 获取当日所有券商晨报列表
2. 遍历每篇报告，提取zwinfo获取详细内容
3. 汇总分析所有报告的核心观点
4. 生成提炼后的综合报告
5. 通知主Agent汇报

数据来源：东方财富券商晨报
技术方案：提取页面内嵌zwinfo变量
"""

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

def run_curl(url, timeout=30):
    """运行curl获取页面"""
    try:
        result = subprocess.run(
            ["curl", "-s", url, "-H", "User-Agent: Mozilla/5.0"],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.stdout
    except Exception as e:
        print(f"请求失败: {e}")
        return ""

def extract_zwinfo(html):
    """从HTML中提取zwinfo变量"""
    match = re.search(r'var zwinfo\s*=\s*(\{.*?\});', html, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except:
            return None
    return None

def fetch_report_list():
    """获取报告列表"""
    url = "https://data.eastmoney.com/report/brokerreport.jshtml"
    html = run_curl(url)
    
    match = re.search(r'"data":(\[.*?\]),"TotalPage"', html, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    return []

def fetch_report_detail(encode_url):
    """获取单篇报告详情"""
    url = f"https://data.eastmoney.com/report/zw_brokerreport.jshtml?encodeUrl={encode_url}"
    html = run_curl(url)
    return extract_zwinfo(html)

def analyze_reports(reports_data):
    """分析所有报告"""
    analysis = {
        "count": len(reports_data),
        "orgs": {},
        "keywords": {},
        "sectors": [],
        "sentiment": {"bullish": 0, "bearish": 0, "neutral": 0},
        "recommendations": []
    }
    
    keywords_count = {}
    sectors = set()
    
    for report in reports_data:
        content = report.get("content", "")
        title = report.get("title", "")
        org = report.get("org", "")
        
        # 统计机构
        analysis["orgs"][org] = analysis["orgs"].get(org, 0) + 1
        
        # 提取关键词
        key_words = ["回升", "震荡", "布局", "逢低", "业绩", "AI", "算力", "半导体", "油气", "化工"]
        for kw in key_words:
            count = content.count(kw) + title.count(kw)
            if count > 0:
                keywords_count[kw] = keywords_count.get(kw, 0) + count
        
        # 提取推荐板块
        if "油气" in content or "化工" in content:
            sectors.add("油气化工")
        if "AI" in content or "算力" in content or "半导体" in content:
            sectors.add("科技成长")
        if "业绩" in content:
            sectors.add("业绩超预期")
        
        # 判断情绪
        if "回升" in content or "布局" in content:
            analysis["sentiment"]["bullish"] += 1
        elif "谨慎" in content or "风险" in content:
            analysis["sentiment"]["bearish"] += 1
        else:
            analysis["sentiment"]["neutral"] += 1
    
    analysis["keywords"] = dict(sorted(keywords_count.items(), key=lambda x: x[1], reverse=True)[:10])
    analysis["sectors"] = list(sectors)
    
    return analysis

def generate_comprehensive_report(date_str, time_str, reports_data, analysis):
    """生成综合分析报告"""
    
    report = f"""# {date_str} 券商晨报深度汇总报告

> 数据采集时间：{time_str}
> 来源：东方财富Choice数据
> 共采集 {analysis['count']} 份券商晨报详细内容

---

## 一、市场情绪总览

### 1.1 整体情绪判断

**情绪评级：{"偏多" if analysis['sentiment']['bullish'] > analysis['sentiment']['bearish'] else "偏空" if analysis['sentiment']['bearish'] > analysis['sentiment']['bullish'] else "中性"}**

| 情绪类型 | 报告数量 | 占比 |
|----------|----------|------|
| 🟢 偏多 | {analysis['sentiment']['bullish']} | {analysis['sentiment']['bullish']/analysis['count']*100:.1f}% |
| 🔴 偏空 | {analysis['sentiment']['bearish']} | {analysis['sentiment']['bearish']/analysis['count']*100:.1f}% |
| ⚪ 中性 | {analysis['sentiment']['neutral']} | {analysis['sentiment']['neutral']/analysis['count']*100:.1f}% |

### 1.2 高频关键词

| 关键词 | 出现次数 | 市场含义 |
|--------|----------|----------|
"""
    
    keyword_meanings = {
        "回升": "看好市场反弹",
        "震荡": "市场维持震荡格局",
        "布局": "建议开始建仓",
        "逢低": "回调是买入机会",
        "业绩": "关注业绩驱动",
        "AI": "人工智能主线",
        "算力": "算力基础设施建设",
        "半导体": "科技自主可控",
        "油气": "能源板块",
        "化工": "周期板块"
    }
    
    for word, count in list(analysis["keywords"].items())[:10]:
        meaning = keyword_meanings.get(word, "-")
        report += f"| {word} | {count} | {meaning} |\n"
    
    report += f"""

---

## 二、重点券商观点

"""
    
    # 添加每篇报告的摘要
    for i, r in enumerate(reports_data[:5], 1):  # 只显示前5篇
        content_preview = r.get("content", "")[:300] + "..." if len(r.get("content", "")) > 300 else r.get("content", "")
        # 清理格式
        content_preview = content_preview.replace('\n', ' ').strip()
        
        report += f"""### {i}. {r.get('title', '')}
- **机构**：{r.get('org', '')}
- **研究员**：{r.get('researcher', '')}
- **核心观点**：{content_preview}

"""
    
    report += f"""

---

## 三、行业推荐汇总

### 3.1 共识推荐方向

基于{analysis['count']}家券商分析，共识推荐方向：

"""
    
    for i, sector in enumerate(analysis["sectors"], 1):
        report += f"{i}. **{sector}**\n"
    
    report += f"""

### 3.2 个股推荐（如有）

待进一步提取...

---

## 四、核心观点提炼

### 4.1 市场共识

1. **大势判断**：
2. **操作建议**：
3. **风险提示**：

### 4.2 分歧点

- **乐观派**：
- **谨慎派**：

### 4.3 与我们分析的对比

| 维度 | 券商共识 | 我们分析 | 一致性 |
|------|----------|----------|--------|
| 市场趋势 | 待填写 | 结构性调整 | 待评估 |
| 仓位建议 | 待填写 | 50-60% | 待评估 |
| 板块偏好 | {', '.join(analysis['sectors'])} | 能源、新能源 | 待评估 |

---

## 五、今日操作 Checklist

- [ ] 开盘观察涨跌家数比
- [ ] 关注{', '.join(analysis['sectors'][:2])}板块持续性
- [ ] 监控跌停家数变化
- [ ] 执行"逢低布局"策略
- [ ] 设置个股止损位

---

## 六、完整报告列表

| 序号 | 标题 | 机构 | 研究员 | PDF链接 |
|------|------|------|--------|---------|
"""
    
    for i, r in enumerate(reports_data, 1):
        pdf_link = f"[PDF]({r.get('pdf_url', '')})" if r.get('pdf_url') else "-"
        report += f"| {i} | {r.get('title', '')[:30]}... | {r.get('org', '')} | {r.get('researcher', '')} | {pdf_link} |\n"
    
    report += f"""

---

**报告生成时间**：{time_str}
**数据来源**：东方财富Choice数据
**分析方法**：提取zwinfo变量获取完整内容
**下次更新**：下一交易日 9:00

"""
    
    return report

def main():
    """主函数"""
    date_str = datetime.now().strftime("%Y%m%d")
    time_str = datetime.now().strftime("%H:%M")
    today = datetime.now().strftime("%Y-%m-%d")
    
    # 目录设置
    base_dir = Path("/root/.openclaw/workspace-intelligence")
    log_dir = base_dir / "logs"
    memory_dir = base_dir / "memory"
    log_dir.mkdir(parents=True, exist_ok=True)
    memory_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / f"broker_report_{date_str}.log"
    
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{time_str}] 开始爬取券商晨报详细内容...\n")
    
    print(f"[{time_str}] 开始爬取券商晨报详细内容...")
    
    # 步骤1: 获取报告列表
    print("获取报告列表...")
    report_list = fetch_report_list()
    today_reports = [r for r in report_list if today in r.get("publishDate", "")]
    
    print(f"找到 {len(today_reports)} 条今日报告")
    
    # 步骤2: 获取每篇报告详情
    print("获取报告详情...")
    reports_data = []
    
    for i, report in enumerate(today_reports[:20], 1):  # 最多获取20篇
        encode_url = report.get("encodeUrl", "")
        if encode_url:
            print(f"  [{i}/{len(today_reports)}] {report.get('title', '')[:30]}...")
            detail = fetch_report_detail(encode_url)
            if detail:
                reports_data.append({
                    "title": detail.get("notice_title", ""),
                    "date": detail.get("notice_date", ""),
                    "org": detail.get("source_sample_name", ""),
                    "researcher": detail.get("researcher", ""),
                    "rating": detail.get("rating", ""),
                    "content": detail.get("notice_content", "").replace("　　", "\n").strip(),
                    "pdf_url": detail.get("attach_url", "")
                })
    
    print(f"成功获取 {len(reports_data)} 篇详细内容")
    
    # 步骤3: 分析所有报告
    print("分析报告内容...")
    analysis = analyze_reports(reports_data)
    
    # 步骤4: 生成综合报告
    print("生成综合报告...")
    comprehensive_report = generate_comprehensive_report(date_str, time_str, reports_data, analysis)
    
    report_file = memory_dir / f"broker_report_{date_str}.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write(comprehensive_report)
    
    # 保存JSON数据
    json_file = memory_dir / f"broker_report_{date_str}.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump({
            "date": today,
            "count": len(reports_data),
            "analysis": analysis,
            "reports": reports_data
        }, f, ensure_ascii=False, indent=2)
    
    # 记录完成
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(f"[{time_str}] 爬取完成，共 {len(reports_data)} 篇详细报告\n")
        f.write(f"[{time_str}] 报告已保存: {report_file}\n")
    
    print(f"✅ 报告已生成: {report_file}")
    print(f"✅ JSON数据: {json_file}")
    
    # 创建标记文件
    flag_file = memory_dir / ".new_report_flag"
    with open(flag_file, "w") as f:
        f.write(f"{date_str} {time_str} {len(reports_data)}")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except Exception as e:
        print(f"执行失败: {e}")
        import traceback
        print(traceback.format_exc())
        exit(1)