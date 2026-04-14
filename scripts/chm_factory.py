import os
import re
import argparse
import subprocess
import shutil
from bs4 import BeautifulSoup

def main():
    parser = argparse.ArgumentParser(description="多文档合一 CHM 工厂 (修复图片路径版)")
    parser.add_argument("inputs", nargs='+', help="输入的 docx 文件路径")
    parser.add_argument("-o", "--output", default="chm_build", help="临时构建目录")
    parser.add_argument("-n", "--name", default="Manual", help="生成的文件名")
    args = parser.parse_args()

    build_dir = os.path.abspath(args.output)
    raw_html = os.path.join(build_dir, "raw_temp.html")
    
    if os.path.exists(build_dir):
        shutil.rmtree(build_dir)
    os.makedirs(build_dir)

    input_paths = [os.path.abspath(p) for p in args.inputs]
    
    # 1. 转换
    print(f"正在合并转换...")
    subprocess.run(["pandoc"] + input_paths + ["-o", "raw_temp.html", "--extract-media", "."], 
                   cwd=build_dir, check=True)

    # 2. 预处理 HTML
    with open(raw_html, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'lxml')

    # 【核心修复】强制修正所有图片路径，确保 chmcmd 能找到
    for img in soup.find_all('img'):
        if img.get('src'):
            img['src'] = f"media/{os.path.basename(img['src'])}"

    # 【2. 自动识别引言样式】（之前的优化）
    for p in soup.find_all('p'):
        text = p.get_text().strip()
        if text.startswith('“') and text.endswith('”'):
            p.name = 'blockquote'
            p['class'] = 'epic-quote'
        elif text.startswith('——') or text.startswith('--'):
            p.name = 'div'
            p['class'] = 'quote-source'

    # 【3. 强制加粗修复】
    # 扫描所有文本节点，把被 ** 括起来的内容强制转为 HTML 加粗
    for p in soup.find_all(['p', 'li', 'div', 'blockquote']):
        content = p.decode_contents()
        if '**' in content:
            new_content = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', content)
            p.clear()
            p.append(BeautifulSoup(new_content, 'html.parser'))

    # --- 样式定义 ---
    CUSTOM_CSS = """
    <style>
    /* --- 1. 基础与正文设置 --- */
    body { 
        font-family: "Microsoft YaHei", sans-serif; 
        font-size: 12pt; /* 小四：确保正文及其内部的斜体/加粗比所有标题都小 */
        line-height: 1.8; 
        padding: 30px; 
        color: #333; 
    }
    p { 
        text-indent: 2em; 
        margin: 1em 0; 
        text-align: justify; 
    }
    img { display: block; max-width: 80%; height: auto; margin: 20px 0; border: 1px solid #ddd; }
    table { border-collapse: collapse; width: 100%; text-indent: 0; margin: 15px 0;}
    th, td { border: 1px solid #ccc; padding: 8px; }

    /* --- 2. 标题层级定制 --- */
    h1, h2, h3, h4, h5 { 
        text-indent: 0; /* 标题不首行缩进 */
        margin-top: 1.5em; 
        margin-bottom: 0.8em;
    }
    
    /* 标题1：30pt，加粗，蓝色，宋体，下划线 */
    h1 { 
        font-size: 30pt; 
        font-weight: bold; 
        color: #0056b3; 
        font-family: "SimSun", "宋体", serif; 
        text-decoration: underline; 
        text-align: center; /* 一级标题通常建议居中，若不需要可删除此行 */
    }
    
    /* 标题2：三号(16pt)，加粗，红色，楷体 */
    h2 { 
        font-size: 16pt; 
        font-weight: bold; 
        color: #C00000; /* 使用暗红色，比纯红更耐看且符合标准 */
        font-family: "KaiTi", "楷体", serif; 
    }
    
    /* 标题3：小三(15pt)，加粗，红色，楷体 */
    h3 { 
        font-size: 15pt; 
        font-weight: bold; 
        color: #C00000; 
        font-family: "KaiTi", "楷体", serif; 
    }
    
    /* 标题4：四号(14pt)，加粗，红色，楷体 */
    h4 { 
        font-size: 14pt; 
        font-weight: bold; 
        color: #C00000; 
        font-family: "KaiTi", "楷体", serif; 
    }
    
    /* 标题5：四号(14pt)，加粗，黑色，宋体 */
    h5 { 
        font-size: 14pt; 
        font-weight: bold; 
        color: #000000; 
        font-family: "SimSun", "宋体", serif; 
    }

    /* --- 3. 强调格式：斜体与加粗 --- */
    /* 斜体 */
    em, i { 
        font-style: italic; 
        font-family: "KaiTi", "楷体", "Times New Roman", serif; 
    }
    /* 加粗 */
    strong, b { 
        font-weight: bold !important;
        color: #000;
    }
    /* 加粗斜体（当同时使用了加粗和斜体时） */
    strong em, em strong, b i, i b {
        font-weight: bold !important;
        font-style: italic;
        font-family: "KaiTi", "楷体", "Times New Roman", serif;
        color: #000;
    }

    /* --- 4. 设定集专属引言排版 --- */
    blockquote.epic-quote, blockquote.lore-quote {
        font-family: "KaiTi", "楷体", "Times New Roman", serif; 
        font-size: 1.05em; /* 基于正文12pt稍微放大一点点，但依然比14pt小 */
        color: #555;
        background-color: #f9f9f9;
        border-left: 4px solid #708090; 
        padding: 10px 15px;
        margin: 15px 0 5px 0;
        text-indent: 0; 
        box-shadow: 1px 1px 4px rgba(0,0,0,0.05); 
    }
    
    div.quote-source, div.lore-source {
        font-family: "KaiTi", "楷体", serif;
        font-style: italic; 
        text-align: right;  
        color: #888;
        margin-top: 0;
        margin-bottom: 20px;
        padding-right: 15px;
        text-indent: 0;
    }
    </style>
        """

    # 3. 切分与链接修复 (逻辑同前)
    HEADING_REGEX = re.compile(r'^h[1-4]$')
    sections = []
    current_nodes = []
    current_title = "扉页与前言"  # 如果在第一个标题前有内容，自动命名为此
    current_level = 1

    # 直接遍历 <body> 下的所有一级子元素
    for element in soup.body.children:
        # 如果遇到了一个新的标题
        if element.name and HEADING_REGEX.match(element.name):
            # 1. 结算上一章：检查之前积累的内容是不是只有一堆没用的回车换行
            content_html = "".join(str(n) for n in current_nodes)
            # 只要里面有文字，或者包含图片/表格，就确认为有效内容，保存下来
            if BeautifulSoup(content_html, 'html.parser').get_text().strip() or '<img' in content_html or '<table' in content_html:
                sections.append({
                    'title': current_title, 
                    'level': current_level, 
                    'nodes': current_nodes
                })
            
            # 2. 初始化新的一章
            current_nodes = [element]
            current_title = element.get_text().strip()
            current_level = int(element.name[1])
        else:
            # 如果不是标题，就塞进当前章节的内容列表里
            current_nodes.append(element)

    # 循环结束后，别忘了把最后一部分也结算进去
    if current_nodes:
        content_html = "".join(str(n) for n in current_nodes)
        if BeautifulSoup(content_html, 'html.parser').get_text().strip() or '<img' in content_html or '<table' in content_html:
            sections.append({
                'title': current_title, 
                'level': current_level, 
                'nodes': current_nodes
            })

    # 统一分配文件名，并建立 ID 映射表以供后续修复跳转链接
    id_to_file = {}
    for i, sec in enumerate(sections):
        sec['file'] = f"section_{i:04d}.html"
        for node in sec['nodes']:
            if hasattr(node, 'attrs') and node.get('id'):
                id_to_file[node['id']] = sec['file']
            if hasattr(node, 'find_all'):
                for child in node.find_all(id=True):
                    id_to_file[child['id']] = sec['file']

    # 修复链接
    for a in soup.find_all('a', href=True):
        if a['href'].startswith('#'):
            tid = a['href'][1:]
            if tid in id_to_file: a['href'] = f"{id_to_file[tid]}#{tid}"

    # 4. 写出文件
    for sec in sections:
        with open(os.path.join(build_dir, sec['file']), 'w', encoding='utf-8') as f:
            f.write(f'<html><head><meta charset="utf-8">{CUSTOM_CSS}</head><body>')
            for n in sec['nodes']: f.write(str(n))
            f.write('</body></html>')

    # 5. 生成 HHP (必须包含图片文件夹引用)
    with open(os.path.join(build_dir, "project.hhp"), 'w', encoding='utf-8') as f:
        f.write(f"[OPTIONS]\nCompiled file={args.name}.chm\nContents file=toc.hhc\nDefault topic={sections[0]['file']}\nLanguage=0x804\nAuto Expand=No\nContents pane navigation=Yes\n[FILES]\n")
        # 写入所有 html
        for sec in sections: f.write(f"{sec['file']}\n")
        # 写入所有图片路径供 chmcmd 扫描
        media_path = os.path.join(build_dir, "media")
        if os.path.exists(media_path):
            for img_file in os.listdir(media_path):
                f.write(f"media/{img_file}\n")

    # 6. 生成 HHC (目录逻辑同前)
    with open(os.path.join(build_dir, "toc.hhc"), 'w', encoding='gbk', errors='replace') as f:
        f.write('<HTML><BODY><UL>\n')
        stack = [0]
        for s in sections:
            lvl = s['level']
            if lvl > stack[-1]: f.write('<UL>\n'); stack.append(lvl)
            elif lvl < stack[-1]:
                while lvl < stack[-1]: f.write('</UL>\n'); stack.pop()
            f.write(f'<LI><OBJECT type="text/sitemap"><param name="Name" value="{s["title"]}"><param name="Local" value="{s["file"]}"></OBJECT>\n')
        while len(stack) > 1: f.write('</UL>\n'); stack.pop()
        f.write('</UL></BODY></HTML>')

    # 7. 编译
    try:
        subprocess.run(["chmcmd", "project.hhp"], cwd=build_dir, check=True)
        shutil.move(os.path.join(build_dir, f"{args.name}.chm"), os.path.join(os.getcwd(), f"{args.name}.chm"))
        print(f"成功！已生成 {args.name}.chm")
    except Exception as e:
        print(f"编译失败: {e}")

if __name__ == "__main__":
    main()
