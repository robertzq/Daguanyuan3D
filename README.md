# 大观园 · 宁荣二府

[**在线漫游**](https://www.rbthusky.cn/daguanyuan/)　·　[跟黛玉进府](https://www.rbthusky.cn/daguanyuan/?place=daiyu)　·　[直达沁芳亭](https://www.rbthusky.cn/daguanyuan/?place=qinfang)　·　[建模笔记与原著线索](src/notes.md)

[![两府一园的鸟瞰图，左为荣国府，右为宁国府，北面是大观园](预览/06%20两府一园.png)](https://www.rbthusky.cn/daguanyuan/)

站在街南，面朝北，左手是[荣国府](https://www.rbthusky.cn/daguanyuan/?place=rong)，右手是[宁国府](https://www.rbthusky.cn/daguanyuan/?place=ning)。沿两府之间的[夹道](https://www.rbthusky.cn/daguanyuan/?place=lane)往里看，尽头便是[大观园](https://www.rbthusky.cn/daguanyuan/?place=garden)的南门。

这座三维园林取材于《红楼梦》。第三回黛玉进府时，大观园尚未建造。为了让读者看清两府与园子的关系，模型把不同回目的场景放在了一起。院落的尺度和布局有想象成分，主要展示街巷、庭院和建筑外观。

## 从哪里逛起

- **沿着第三回走一遍**　打开「府园导览」，点「黛玉进府」。镜头从宁府门前向西，经过荣府大门，转入西角门，穿过垂花门，最后停在[贾母院](https://www.rbthusky.cn/daguanyuan/?place=matriarch)。
- **从桥上看水路**　在[沁芳亭](https://www.rbthusky.cn/daguanyuan/?place=qinfang)拉近镜头，看石板和白栏怎样穿亭而过。转向岸边，找一找[潇湘馆](https://www.rbthusky.cn/daguanyuan/?place=xiaoxiang)的竹林和[怡红院](https://www.rbthusky.cn/daguanyuan/?place=yihong)的红廊。
- **同一处景，三种光线**　全景共有 26 个视角。停在[藕香榭](https://www.rbthusky.cn/daguanyuan/?place=ouxiang)，依次切换晴日、晚霞与灯夜，看水中倒影随光线变化。

| [沁芳亭 · 晴日](https://www.rbthusky.cn/daguanyuan/?place=qinfang) | [沁芳亭 · 灯夜](预览/02%20沁芳亭灯夜.png) |
| :---: | :---: |
| ![晴日桥亭](预览/13%20沁芳亭晴日.png) | ![入夜灯影](预览/02%20沁芳亭灯夜.png) |

[穿亭过桥](预览/14%20穿亭过桥.png)　·　[贾氏宗祠](预览/09%20贾氏宗祠.png)　·　[荣府灯夜](预览/10%20荣府灯夜.png)　·　[全部预览](预览/)

## 漫游操作

鼠标左键拖动旋转，右键拖动平移，滚轮缩放。触屏上单指拖动旋转，双指平移或捏合缩放。点总览里的三块地名牌可以直达两府或园内。

| 想做什么 | 键盘 |
| --- | --- |
| 打开府园导览、开始黛玉进府路线 | `M`、`D` |
| 切换视角、播放或暂停漫游 | `←` `→`、空格 |
| 前往荣国府、宁国府、大观园 | `F`、`N`、`G` |
| 切换晴日、晚霞、灯夜 | `1`、`2`、`3` |
| 显示地点、隐藏或恢复界面 | `L`、`H` |
| 重置当前视角、回到总览 | `R`、`Home` |

## 在本地运行

1. 下载并解压完整仓库。用 **Godot 4.7.1** 导入 [godot/project.godot](godot/project.godot)。
2. 等待首次资源导入完成，按 `F5` 运行。工程已附带两份 GLB 模型、导览数据和中文字体，可直接离线漫游。
3. 如需编辑模型，用 **Blender 5.2.2 LTS** 打开 [Daguanyuan.blend](blender/Daguanyuan.blend)。集合 01 至 07 是大观园，集合 09 是宁荣二府与府前街。

自行导出网页版时，请先安装与 Godot 版本匹配的导出模板，再用工程中的 `Web` 预设导出至 `web/index.html`。在仓库根目录执行 `python -m http.server 8000 --bind 127.0.0.1 --directory web`，用支持 WebGL 2 的浏览器访问 [本地预览](http://127.0.0.1:8000/)。

### 可选重建

要从几何脚本重新生成模型，需准备 Python、Shapely 2.1 或以上版本、fontTools 和 Noto Sans SC 可变字体。先运行 [garden.py](src/garden.py)，再用 Blender 执行 [blender_model.py](src/blender_model.py)。重建会覆盖模型，手工修改请先另存。[完整步骤与坐标约定](src/notes.md#从脚本重建)

## 资料与署名

- 文学依据见[原著回目与设计取舍](src/notes.md#原著线索)，各处景点解说见[制作说明与资料](https://www.rbthusky.cn/daguanyuan/licenses.html)。
- 实时渲染与交互使用 Godot Engine，见 [Godot MIT 许可](data/Godot-license.txt)。
- 界面正文字体源自 Noto Sans SC，标题字体源自 Noto Serif SC，均使用字形子集。见 [SIL Open Font License 1.1](data/OFL.txt)。
