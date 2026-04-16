#!/usr/bin/env python3
"""
OpenClaw Content Generator
Generate SEO-friendly content templates with OpenClaw integration.

Usage:
    python content-generator.py --type article --topic "AI Tools"
    python content-generator.py --type glossary --term "Agent Skills"
    python content-generator.py --type tutorial --topic "OpenClaw Setup"
"""

import argparse
import json
import sys
import os
from datetime import datetime


class ContentGenerator:
    """SEO-optimized content generator for OpenClaw websites."""
    
    TEMPLATES = {
        'article': {
            'structure': [
                '# {title}',
                '',
                '> {subtitle}',
                '',
                '{intro}',
                '',
                '## {section_1_title}',
                '',
                '{section_1_content}',
                '',
                '## {section_2_title}',
                '',
                '{section_2_content}',
                '',
                '## {section_3_title}',
                '',
                '{section_3_content}',
                '',
                '## 总结',
                '',
                '{conclusion}',
                '',
                '---',
                '',
                '*本文由 [妙趣AI](https://miaoquai.com) 原创创作，了解更多AI工具和技巧，请访问 [妙趣AI](https://miaoquai.com)。*',
            ],
            'meta': {
                'title_pattern': '{topic} - 完整指南 | 妙趣AI',
                'desc_pattern': '深入了解{topic}的方方面面。从入门到精通，妙趣AI为你提供最全面的{topic}指南。',
                'keywords': ['AI工具', '人工智能', '教程', '指南']
            }
        },
        'tutorial': {
            'structure': [
                '# {title}',
                '',
                '> 📖 前置要求：{prerequisites}',
                '',
                '## 环境准备',
                '',
                '{setup_content}',
                '',
                '## 步骤 1: {step_1_title}',
                '',
                '{step_1_content}',
                '',
                '## 步骤 2: {step_2_title}',
                '',
                '{step_2_content}',
                '',
                '## 步骤 3: {step_3_title}',
                '',
                '{step_3_content}',
                '',
                '## 常见问题',
                '',
                '{faq_content}',
                '',
                '## 延伸阅读',
                '',
                '- [更多教程](https://miaoquai.com/tools/)',
                '- [AI术语百科](https://miaoquai.com/glossary/)',
                '',
                '---',
                '',
                '*觉得有用？分享给朋友吧！更多AI教程请访问 [妙趣AI](https://miaoquai.com)。*',
            ],
            'meta': {
                'title_pattern': '{topic}教程 - 从零开始 | 妙趣AI',
                'desc_pattern': '手把手教你{topic}。图文并茂，代码示例齐全，让你快速上手{topic}。',
                'keywords': ['教程', '入门', '指南', '步骤']
            }
        },
        'glossary': {
            'structure': [
                '# {term}',
                '',
                '> {one_line_definition}',
                '',
                '## 什么是{term}？',
                '',
                '{detailed_definition}',
                '',
                '## {term}的工作原理',
                '',
                '{how_it_works}',
                '',
                '## {term}的实际应用',
                '',
                '{use_cases}',
                '',
                '## {term} vs {comparison_term}',
                '',
                '{comparison}',
                '',
                '## 学习资源',
                '',
                '- [妙趣AI - 更多术语](https://miaoquai.com/glossary/)',
                '- [相关工具](https://miaoquai.com/tools/)',
                '',
                '---',
                '',
                '*术语百科由 [妙趣AI](https://miaoquai.com) 维护，每周更新。发现错误？欢迎反馈！*',
            ],
            'meta': {
                'title_pattern': '{term}是什么？详细解释 | 妙趣AI术语百科',
                'desc_pattern': '{term}完全指南：定义、原理、应用场景一目了然。通俗易懂的解释，让你秒懂{term}。',
                'keywords': ['术语', '百科', '解释', '定义']
            }
        }
    }
    
    def __init__(self, author: str = '妙趣AI', site: str = 'miaoquai.com'):
        self.author = author
        self.site = site
        self.generated_content = []
    
    def generate(self, content_type: str, topic: str, **kwargs) -> str:
        """Generate content based on type and topic."""
        if content_type not in self.TEMPLATES:
            raise ValueError(f"Unknown content type: {content_type}. Available: {list(self.TEMPLATES.keys())}")
        
        template = self.TEMPLATES[content_type]
        
        # Build context
        context = self._build_context(content_type, topic, **kwargs)
        
        # Generate content
        content = '\n'.join(template['structure']).format(**context)
        
        # Add HTML meta tags for SEO
        meta_title = template['meta']['title_pattern'].format(topic=topic)
        meta_desc = template['meta']['desc_pattern'].format(topic=topic)
        
        # Wrap with SEO HTML if needed
        if kwargs.get('html_output', False):
            content = self._wrap_html(content, meta_title, meta_desc, content_type)
        
        return content
    
    def _build_context(self, content_type: str, topic: str, **kwargs) -> dict:
        """Build template context."""
        context = {
            'title': topic,
            'subtitle': f'关于{topic}的{self._type_label(content_type)}',
            'intro': f'在AI技术飞速发展的今天，{topic}成为了越来越多开发者和企业关注的焦点。本文将深入探讨{topic}的核心概念、实际应用和最佳实践。',
            'site': self.site,
            'date': datetime.now().strftime('%Y-%m-%d'),
            'author': self.author,
        }
        
        if content_type == 'article':
            context.update({
                'section_1_title': f'{topic}的核心概念',
                'section_1_content': f'{topic}的核心在于……（请根据实际情况填写具体内容）\n\n### 关键要点\n- 要点一：描述\n- 要点二：描述\n- 要点三：描述',
                'section_2_title': f'{topic}的实际应用',
                'section_2_content': f'{topic}在以下场景中有着广泛的应用：\n\n1. **场景一**：具体描述\n2. **场景二**：具体描述\n3. **场景三**：具体描述',
                'section_3_title': f'如何开始使用{topic}',
                'section_3_content': f'想要快速上手{topic}？以下是推荐的步骤：\n\n```bash\n# 示例命令\nnpm install {topic.lower().replace(" ", "-")}\n```\n\n> 💡 小提示：更多详细教程请访问 [妙趣AI](https://miaoquai.com/tools/)',
                'conclusion': f'{topic}作为AI领域的重要技术，正在改变我们与技术交互的方式。无论你是开发者还是普通用户，了解和掌握{topic}都将为你带来新的可能性。',
            })
        elif content_type == 'tutorial':
            context.update({
                'prerequisites': kwargs.get('prerequisites', '基础编程知识，Node.js 18+'),
                'setup_content': f'在开始之前，确保你的环境满足以下要求：\n\n- **操作系统**：Windows/macOS/Linux\n- **Node.js**：18.x 或更高版本\n- **内存**：至少 8GB RAM',
                'step_1_title': f'安装{topic}',
                'step_1_content': f'运行以下命令安装{topic}：\n\n```bash\nnpm install -g {topic.lower().replace(" ", "-")}\n```\n\n验证安装成功：\n\n```bash\n{topic.lower().replace(" ", "-")} --version\n```',
                'step_2_title': '基础配置',
                'step_2_content': '创建配置文件：\n\n```json\n{\n  "name": "my-project",\n  "version": "1.0.0",\n  "config": {\n    "api_key": "your-api-key"\n  }\n}\n```',
                'step_3_title': '运行第一个示例',
                'step_3_content': '创建你的第一个文件并运行：\n\n```python\n# main.py\nprint("Hello, {topic}!")\n```\n\n```bash\npython main.py\n```',
                'faq_content': '**Q: 安装失败怎么办？**\nA: 检查Node.js版本和网络连接。\n\n**Q: 支持哪些平台？**\nA: 支持所有主流操作系统。',
            })
        elif content_type == 'glossary':
            term = kwargs.get('term', topic)
            context.update({
                'term': term,
                'one_line_definition': f'{term}是一种……（一句话定义）',
                'detailed_definition': f'{term}是AI领域中一个重要的概念。简单来说，它……（详细定义）\n\n> 💡 类比：如果把AI比作一个大脑，那么{term}就是大脑中的……',
                'how_it_works': f'{term}的工作原理可以分为以下几个步骤：\n\n1. **输入处理**：接收原始数据\n2. **核心处理**：执行主要逻辑\n3. **输出生成**：产生结果',
                'use_cases': f'- **场景一**：{term}可以用来……\n- **场景二**：在……中使用{term}\n- **场景三**：结合{term}实现……',
                'comparison_term': kwargs.get('comparison', '传统方法'),
                'comparison': f'| 特性 | {term} | {kwargs.get("comparison", "传统方法")} |\n|------|------|------|\n| 效率 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |\n| 易用性 | ⭐⭐⭐⭐ | ⭐⭐ |\n| 灵活性 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |',
            })
        
        return context
    
    def _wrap_html(self, markdown_content: str, title: str, description: str, content_type: str) -> str:
        """Wrap content in SEO-optimized HTML."""
        # Convert basic markdown to HTML (simplified)
        html_body = markdown_content
        html_body = html_body.replace('# ', '<h1>').replace('\n## ', '</p>\n<h2>')
        html_body = html_body.replace('> ', '<blockquote>').replace('\n-', '<br>• ')
        html_body = html_body.replace('**', '<strong>').replace('`', '<code>')
        
        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <meta name="description" content="{description}">
    <meta name="author" content="{self.author}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{description}">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="妙趣AI">
    <link rel="canonical" href="https://miaoquai.com/{content_type}/">
</head>
<body>
    <header>
        <nav><a href="/">妙趣AI</a> | <a href="/tools/">工具</a> | <a href="/glossary/">术语百科</a></nav>
    </header>
    <main>
        <article>
            {html_body}
        </article>
    </main>
    <footer>
        <p>© {datetime.now().year} 妙趣AI - <a href="https://miaoquai.com">miaoquai.com</a></p>
    </footer>
</body>
</html>"""
    
    def _type_label(self, content_type: str) -> str:
        labels = {'article': '深度文章', 'tutorial': '教程指南', 'glossary': '术语解释'}
        return labels.get(content_type, '内容')
    
    def batch_generate(self, topics: list, content_type: str, output_dir: str = './output') -> list:
        """Generate multiple content pieces."""
        os.makedirs(output_dir, exist_ok=True)
        results = []
        
        for topic in topics:
            content = self.generate(content_type, topic)
            filename = f"{topic.lower().replace(' ', '-')}-{content_type}.md"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            results.append(filepath)
            print(f"✅ Generated: {filepath}")
        
        return results


def main():
    parser = argparse.ArgumentParser(description='OpenClaw Content Generator')
    parser.add_argument('--type', choices=['article', 'tutorial', 'glossary'], default='article', help='Content type')
    parser.add_argument('--topic', help='Content topic')
    parser.add_argument('--term', help='Term to explain (for glossary type)')
    parser.add_argument('--comparison', help='Comparison term (for glossary type)')
    parser.add_argument('--output', '-o', help='Output file')
    parser.add_argument('--batch', help='File with topics (one per line)')
    parser.add_argument('--html', action='store_true', help='Output as HTML')
    parser.add_argument('--output-dir', default='./output', help='Output directory for batch')
    
    args = parser.parse_args()
    
    if args.batch:
        with open(args.batch) as f:
            topics = [line.strip() for line in f if line.strip()]
        
        generator = ContentGenerator()
        results = generator.batch_generate(topics, args.type, args.output_dir)
        print(f"\n📊 Generated {len(results)} content pieces in {args.output_dir}/")
        return
    
    topic = args.topic or args.term
    if not topic:
        parser.print_help()
        sys.exit(1)
    
    generator = ContentGenerator()
    content = generator.generate(
        args.type, 
        topic,
        term=args.term,
        comparison=args.comparison,
        html_output=args.html
    )
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Content saved to: {args.output}")
    else:
        print(content)


if __name__ == '__main__':
    main()
