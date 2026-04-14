---
name: docx2chm
description: "将Word文档(docx)转换为chm帮助文件。适用于用户要求将Word文档转换成chm格式的帮助文件、创建chm手册、生成HTML Help项目文件、合并多个docx为一个chm等场景。会自动处理标题层级、生成工程文件并编译chm。确保在用户提到docx转chm、word转help、创建chm手册、合并docx文件时使用此skill。"
---

# Docx to CHM Converter

## Overview

使用 `scripts/chm_factory.py` 脚本将一个或多个 docx 文档合并转换为一个 CHM 帮助文件。

## Usage

```bash
# 使用绝对路径运行
python ~/.agents/skills/docx2chm/scripts/chm_factory.py input.docx
```

### Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `inputs` | 输入的 docx 文件路径 (至少1个) | required |
| `-o, --output` | 临时构建目录 | `chm_build` |
| `-n, --name` | 生成的 CHM 文件名 (不含扩展名) | `Manual` |

### Examples

```bash
# 转换单个文件
python ~/.agents/skills/docx2chm/scripts/chm_factory.py manual.docx

# 转换多个文件
python ~/.agents/skills/docx2chm/scripts/chm_factory.py chapter1.docx chapter2.docx chapter3.docx

# 指定输出目录和文件名
python ~/.agents/skills/docx2chm/scripts/chm_factory.py doc1.docx doc2.docx -o my_build -n UserGuide
```

## Dependencies

确保以下工具已安装:

- **Python packages**: `beautifulsoup4`, `lxml`
- **System tools**: `pandoc`, `chmcmd`

安装 Python 依赖:
```bash
pip install beautifulsoup4 lxml
```

安装系统工具 (Ubuntu/Debian):
```bash
sudo apt-get install pandoc
# chmcmd 通常需要从源码编译或使用 wine+hha
```

安装系统工具（Archlinux）:
```bash
sudo pacman -S pandoc fpc
```

## Workflow

### Step 1: 验证输入文件

1. 检查所有 docx 文件是否存在
2. 确认文件可读

### Step 2: 执行转换

运行 `chm_factory.py`，脚本会自动完成以下步骤:

1. **Pandoc转换** - 使用 pandoc 将所有 docx 合并转换为 HTML
2. **图片处理** - 提取图片到 `media/` 目录并重写路径
3. **HTML切分** - 按标题层级 (h1-h6) 切分为多个 section 文件
4. **链接修复** - 修复文档内锚点链接，指向正确的 section 文件
5. **生成HHP** - 创建 HTML Help Project 工程文件
6. **生成HHC** - 创建 Table of Contents 目录文件 (GBK编码)
7. **编译CHM** - 使用 chmcmd 编译生成 CHM 文件

### Step 3: 验证输出

- 检查生成的 `.chm` 文件是否在当前目录
- 确认文件大小合理 (非空)

## Features

| Feature | Description |
|---------|-------------|
| 多文档合并 | 将多个 docx 文件按命令行顺序合并为一个 CHM |
| 自动目录 | 根据文档标题 (h1-h6) 自动生成目录结构 |
| 图片处理 | 自动提取并重写图片路径，确保 CHM 中正确显示 |
| 链接修复 | 自动修复文档内锚点链接 |
| 中文支持 | 完整支持中文文档，目录使用 GBK 编码 |
| 自定义输出 | 支持指定输出目录和文件名 |

## Error Handling

| Error | Solution |
|-------|----------|
| `pandoc not found` | 确保 pandoc 已安装并在 PATH 中 |
| `chmcmd not found` | 确保 chmcmd 已安装 |
| 编译失败 | 检查是否有缺失的图片文件或无效链接 |
| 中文乱码 | 确认系统支持 GBK 编码 |

## File Structure

```
docx2chm/
├── SKILL.md           # 本文件
└── scripts/
    └── chm_factory.py # 主转换脚本
```

## Notes

- 脚本会在当前工作目录生成 CHM 文件，而非构建目录
- 构建目录默认名为 `chm_build`，可使用 `-o` 参数自定义
- 图片会被提取到构建目录的 `media/` 子目录
- 生成的 CHM 文件名可通过 `-n` 参数指定 (不含扩展名)
