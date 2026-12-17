# 宝宝照片绘本 · Baby Photo Picturebook

把一张宝宝照片和一个成长故事做成横版中文绘本。适合出生纪念、百日照、生日和成长故事。

## 使用方法

下载并解压仓库，将含有 `SKILL.md` 的目录命名为 `baby-photo-picturebook`，放入支持本地技能的应用的技能目录。使用环境需要支持参考图生图和 Python 脚本执行。

对助手说「帮我做一本宝宝成长绘本」。助手会依次询问宝宝照片、故事要求和画风。已经提供的信息会直接沿用。

- 默认 10 页，横版 4:3，可指定页数和文案。
- 默认淡彩水彩，也可以上传画风参考图或描述想要的风格。
- 每页直接生成带中文的图片，按场景调整文字位置与景别。
- 按页展示图片，再交付图片 ZIP 和 PDF。实际展示方式取决于应用。

## 合册脚本

脚本只合并已经带字的成品图。生成图片需要由支持生图的助手完成。

```bash
python -m pip install Pillow reportlab pypdf
python scripts/compose_book.py --config "project/book.json" --outdir "project/output"
```

将 [示例配置](assets/example-book.json) 复制为 `project/book.json`。图片路径相对于配置文件，使用横版 4:3、不透明的 PNG 或 JPEG。逐页检查文字、人物和构图后，把对应的 `verified` 改为 `true`。输出目录必须为空或尚未创建。

## 隐私提示

请使用有权处理的照片，提前了解所用生图服务如何处理上传素材。将私人照片、绘本和项目配置保存在公开仓库之外。

[技能说明](SKILL.md) · [故事结构](references/story-arc.md) · [图文提示词](references/prompt-recipes.md)
