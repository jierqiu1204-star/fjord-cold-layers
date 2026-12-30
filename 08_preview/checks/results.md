# 复验记录

系统为 macOS 27.2.1，arm64。Blender 5.3.1，Cycles CPU。将工程复制到同一台电脑的另一目录后，以出厂设置禁用脚本自动运行，重新打开工程。以下保留两条命令和控制台中所有 FJORD_ 结果行。其余 Blender 启动信息含本机目录，已省略。

~~~text
$ /usr/sbin/taskpolicy -b Blender -b --factory-startup --disable-autoexec -t 1 -noaudio --python-exit-code 1 -P 08_preview/checks/check_motion.py
FJORD_CHECK Blender 5.3.1 Cycles 20 samples max AgX AgX - Medium High Contrast
FJORD_CHECK frames=300 resolution=1920x1080 fps=30 PNG=RGB16 camera=1 missing=0
FJORD_CHECK objects=474 parts=464 materials=19 meshes=432 bones=12 animation_curves=31
FJORD_CHECK panel_gap_BU=0.030000 pitch_BU=0.610000 frame45_to_300_margin=0.047922 home_return=PASS seek_150=PASS
FJORD_CHECK baked_samples=302 matrix_pairs=142200 max_abs_matrix=0 max_abs_optics_lights=0 result=PASS

$ /usr/sbin/taskpolicy -b Blender -b --factory-startup --disable-autoexec -t 1 -noaudio --python-exit-code 1 -P 08_preview/checks/check_edit.py
FJORD_EDIT picture=300 frames=1-300 audio=2 relative_assets=302 missing=0 fps=30 result=PASS

~~~

## 画面与装配

- 一条连续镜头，自第 1 帧起共 300 帧。帧 1 至 44 是由门缝和把手开始的局部特写。从第 45 帧起，各零件包围盒到画框的最小归一化边距是 0.04792。
- 每帧检查门组件与搁板和抽屉之间的横向或纵向分离量。最小值 0.030000 个场景单位。四片搁板中心垂直间距均为 0.61 个场景单位。检查范围为运动通道和部件包围盒。
- 直接跳至第 150 帧与从头播放至该帧的物体变换对照通过。源工程和独立烘焙版核对 142,200 组世界矩阵，最大绝对偏差为 0。另核对焦距、焦点距离、光圈和灯光能量。
- PNG 图片的 IHDR、数据块 CRC、帧号和文件哈希逐项核实。共 300 张不同的 16 位图。对成片按帧解码与图序在同一 256 × 144 尺寸上做 RGB 绝对差核对。以 0 至 255 计，最大单帧平均误差 2.1741，全片平均误差 1.9181。

## 三处关键位置

下列数值为与对应原帧的 RGB 平均绝对差，按 8 位通道取值。由副本在另一路径独立复渲，同时核对 VSE 时间线和压缩片。完整数值见 [comparison.json](comparison.json)。

| 帧 | 烘焙版复渲 | 剪辑时间线 | 成片解码 |
| ---: | ---: | ---: | ---: |
| 1 | 0.026340 | 0.000127 | 0.883338 |
| 150 | 0.035003 | 0.000693 | 0.982722 |
| 300 | 0.006527 | 0.000675 | 0.824048 |

## 声音

两个 48 kHz 立体声 WAV 叠加后，与剪辑工程混录的同位样本相关系数为 1.000000。与成片 AAC 解码的同位样本相关系数为 0.999932。成片视频和声音时长分别为 10.000000 秒和 10.000000 秒。见 [sound.json](sound.json) 与 [streams.json](streams.json)。
