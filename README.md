# 冷藏层次　/　FJORD

橙色把手离开门体。门板向左，顶盖抬升，换热器随镜头转向露出铜管。等导轨前方让开，四片搁板和果蔬抽屉先后滑出。合拢时，先听见落槽声，再听见门封吸合。

[10 秒成片](07_output/Fjord_1080p30.mp4)　·　[720p 小样](08_preview/S01/Fjord_720p30.mp4)　·　[首中尾对照](08_preview/S01/Contact.jpg)　·　[同帧复渲](08_preview/S01/Match.jpg)

![八个运动位置](08_preview/Fjord.jpg)

## 打开与调整

请取回完整目录，并保留各文件相对位置。源工程、烘焙副本可分别打开。剪辑工程还要用到图序和两个声音文件。

| 用途 | 打开文件 | 操作 |
| --- | --- | --- |
| 调整产品和动作 | [主工程](01_project/5728.blend) | 使用 Blender 5.3.1。打开时定位在第 150 帧。跳到第 1 帧后播放，数字键盘 0 可切换相机视角。 |
| 调整行程 | 主工程的 00 集合 | 选择 ASSEMBLY，在姿态模式编辑骨骼的动画曲线。Handle 继承 Door，四根 Tray 继承 Carriage，Manifold 继承 Cooling。需要显示骨架时打开视图叠加。 |
| 调整表面与摄影 | 主工程的 01 至 12 集合 | 修改节点材质与倒角。11 是灯组，12 是带焦点、焦距和光圈动画的相机。温度读数使用独立发光几何段。 |
| 直接检查已采样运动 | [烘焙工程](03_cache/Fjord_Baked.blend) | 31 个活动通道逐帧采样。0 和 301 仅作快门边界，输出 1 至 300。修改原工程后需自行同步生成新的烘焙副本。 |
| 调整混录和剪辑 | [剪辑工程](05_edit/Fjord_Edit.blend) | 通道 1 为音乐，通道 2 为拟音，通道 3 为完整图序。两条声音自第 1 帧开始，音量均为 1。VSE 使用标准 sRGB，不再应用一次 AgX。 |

## 看片和复验

- S01 为一镜到底。第 1 帧看把手滚花，第 103 帧看门板避让，第 150 帧查看分层，第 164 帧查看最大展开，第 221 帧看搁板回位，第 267 帧看密封，第 300 帧看整机。
- 图序共 300 张，每张 1920 × 1080、RGB PNG 16 位，30 fps，10.000 秒。Cycles 的采样上限为 20，自适应阈值 0.044，最少 6 样本。固定种子，OpenImageDenoise，快门 0.42 帧，AgX / Medium High Contrast，曝光 -0.24。主工程输出到同级 04_render 下的 S01 目录。建议另存后复渲，避免覆盖原件。
- 本件以机械刚性装配为主。门板、搁板和管线直接绑定到骨骼。没有流体、刚体物理、布料、烟火、粒子或模拟节点，无未提交的仿真数据。材质和模型均内置。无外链库、外部贴图、外部字体、自动运行脚本或插件依赖。
- 仅使用 Blender 内置视频剪辑器安排图序和两条 PCM 音轨。成片由随附脚本用 FFmpeg 汇合图序和两条声音，H.264 / AAC，色彩转换采用 BT.709 矩阵和 sRGB 传输特性。没有中间补帧、片速改变、外部调色或 AE 工程。

从完整目录根部运行下列检查。第一项只需要 Python 3 标准库。中间两项使用 Blender 自带的 Python 和 NumPy。将 blender 替换为本机可执行文件路径。最后一行可选，需要 FFmpeg 和 libx264，输出重建片，不覆盖交付的成片。

~~~sh
python3 -B 08_preview/checks/verify_files.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_motion.py
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P 08_preview/checks/check_edit.py
python3 -B 05_edit/export_master.py --output Fjord_check.mp4
~~~

[逐帧与校验记录](08_preview/checks/frames.csv)　·　[分镜](shotlist.csv)　·　[工程与授权清单](manifest.json)　·　[创作与素材来源](02_assets/Source_and_rights.md)　·　[交付附件](02_assets/Annex.md)

本仓库用于委托交付与复核。未为公众另行提供开源许可。制作使用 OpenAI Codex 辅助编程与 OpenAI Sound 生成器乐及拟音，具体范围见来源说明。
