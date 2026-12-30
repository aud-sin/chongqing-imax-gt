# 模型与数据说明

## 尺寸从哪里来？
- 已知：名义幕架宽 23.10 米、高 16.10 米；幕布包装标注宽 23.31 米、高 15.60 米。
- 施工期测角：第 11 排中间水平约 51.25°、垂直约 38.06°；第 8 排中间水平约 61.64°、垂直约 45.80°。这些是对施工期边界的测量，不是装幕后的实测。
- 默认情景（编号 0）：假设幕面横向弧深 1.155 米、纵向拉伸 2%，边缘各留 5 厘米。1.43:1 有效画面约宽 22.61 米、高 15.81 米。其他情景用来比较不同假设。
- 座位尺寸、眼高、台阶、墙面及装饰均含合理估算；橙色座椅位置与装修细节仅作示意。

幕架、幕布出厂尺寸、张紧后的幕面、实际投影边界不是同一回事。曲率及有效画面需要完工后复测。参考：[Harkness 银幕尺寸](https://www.harkness-screens.com/cinema-screen-data)、[Barco 曲面银幕资料](https://infopages.barco.com/rs/141-TQB-685/images/Screencurves.pdf)。这些通用技术资料不能证明本厅的实际施工方式。

## 如何理解角度？
- 水平角与垂直角：从眼睛看向银幕两侧或上下边缘的角度，越大意味着画面占据视野越多。
- 中心仰角：看银幕正中心时需要向上抬多少。
- 平视高度：水平看向银幕中线时，视线落在银幕底部以上的相对高度。
- 水平方位角差与两条射线的空间夹角略有区别，数据分别保存为 H 与 H_ray；垂直角也有 V 与 V_ray 两种口径。网页采用方位角差和垂直仰角差。
- 遮挡结果是假想头部与模型椅背的抽样计算，不保证真实满座时没有遮挡。

## 数据文件
- audit.csv：全部情景的座位指标。scenario=0 为网页默认情景，ratio 为画幅；角度单位为度，距离为米，level_fraction 为从底向上的比例（0–1）。
- cases.csv：每种情景的幕面尺寸及画幅边界。
- centres.csv：每排靠中轴的代表座位；stress.csv：改变眼位、银幕参数时的结果范围。
- R04_seats.csv：座位坐标（Blender 世界坐标 X、Y、Z；Z 为眼高）。viewer_right 为观众右侧正方向，与 X 反号。
- R04_cams.csv、R04_rays.csv、R04_obstacles.csv：相机、空厅遮挡抽样及首次命中记录；其中部分幕面接缝命中属数值边界疑点。
- heads.csv：假想前排头顶遮挡抽样。measured.csv：施工期测角读数，编号用于区分测量样本。

## 打开模型
建议使用 Blender 4.3 或更新版本，优先打开原生 .blend 文件。默认相机为 House。可切换 Gallery、Detail、Stairs、R09_S17 等相机看不同位置。手机模拟相机 LastWide、LastNormal 应使用 1200 × 900 的画幅，其他相机使用 1200 × 800。直接导入 GLB 时，Blender 可能按当前画幅调整手机相机焦距，附有修正脚本 import_glb.py。

## 重新生成
原始网页和模型均可直接使用，不必运行这些脚本。以下仅供想修改模型的用户参考。

模型：需要 Python 3、NumPy、Blender 4.3.2；Pillow 用于重新生成程序纹理。在一个新的工作目录复制 source/model 的内容后运行：

```sh
python compute.py
blender -b --python-exit-code 1 -P build.py -- CQ-GT-R04-House
```

compute.py 会写出几何与角度数据；原始 params.json 保留座位相关参数，弧面使用 compute.py 生成的 mesh.json，而不是 params.json 中的旧 sag 字段。build.py 拒绝覆盖已有同名模型。

网页：需要 Python 3 和 NumPy。从仓库根目录运行：
```sh
python source/web/build.py
```
生成 GT345.html。它由 source/web/page.in、最终 GLB 和 data/R04_seats.csv 组成。
