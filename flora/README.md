# 万方安和的夏季植被

## 依据与推演

刘仁皓、刘畅、赵波[《万方安和九咏空间再探》表二与脚注](https://www.dpm.org.cn/Uploads/File/2018/06/01/u5b112236babf8.pdf#page=6)整理了清代御制诗。雍正十一年的秋诗提及枫树，嘉庆二年和道光四年的诗提及松、竹。本场景以青绿枫叶、平展的油松枝层和小片竹林表现这几类植物。诗文未给出咸丰十年树木的株位、数量和尺寸，具体种类和位置属于环境推演。

[清代皇家园林研究中心的园内植物研究](https://iqh.ruc.edu.cn/old/qdhjylyjzx/xszl/hwyj/588ce159a2504578a05eb92f6c5a9f16.htm)把油松、国槐、早园竹、荷、香蒲等列入历史用种。[圆明园管理处的植物配置说明](https://www.yuanmingyuanpark.cn/ts/zjsq/202005/t20200508_4403013.html)指出历史上宜以旱柳为主，现今游路多用垂柳。柳、槐、荷和香蒲采用园内类比，尚无万方安和当年具体种植位置的直接依据。林下小灌丛只表现群落形态。

荷花参考[管理处的实景摄影](https://www.yuanmingyuanpark.cn/xw/202106/t20210630_4471592.html)与 [USGS 莲的形态记录](https://nas.er.usgs.gov/queries/FactSheet.aspx?speciesID=244)。近景花有分立花瓣、花丝、花药和花托，近景莲蓬的凹穴与种子各有几何。盾状荷叶从叶柄向叶沿放射，浮叶与挺水叶弯曲程度不同。树形参照[油松](https://lyt.ln.gov.cn/lyt/ggfw/kjfw/szk/lzzwmsk/C9C31114C7C64756ADEB37D0A216A29A/index.shtml)、[早园竹](https://bamboo.jxau.edu.cn/info/1015/1110.htm)、[旱柳](https://www.iplant.cn/info/%E6%97%B1%E6%9F%B3?t=focn)和[垂柳](https://www.iplant.cn/info/%E5%9E%82%E6%9F%B3?t=z)的植物学描述。模型与着色器由本模块生成，未贴用参考照片。

## 在 Blender 中复用

以米为单位，项目根目录放入 Python 搜索路径。每个函数都返回可变换的根对象，林地生成函数返回集合。示例坐标仅用于独立检视模型。

```python
import flora
from flora import groves

flora.lotus(0, 0, seed=2, kind='bloom', height=.69, radius=.112)
flora.lotus(.35, .19, seed=5, kind='pod')
flora.leaf(.31, .09, seed=4, dew=True)
flora.pond(0, 1.5, 2, 1.1, seed=258)
flora.bank(0, -1, z=.04)
flora.willow(1, -2, z=.81, seed=3, height=8, weeping=False)
flora.bamboo(3, -1, z=.75, seed=1, height=4.2)
# 已具备地表采样函数 height(x, y) 时再调用
# groves.build(height)
```

- 水生植物以水面为 Z 原点，乔灌草竹以土面为原点。花型可用 bloom、bud、pod。荷塘的 rx、ry 表示种植椭圆的半轴。高精叶的 dew 开关控制几何露珠。
- 近景归入 Flora 集合。林地归入 Grove，距中宇 32–240 米，按距中宇的距离分三档。三桥外侧、东侧院落、长堤和相邻地标留有空地。全园扩展前须按新建筑基址重划避让范围。
- 松槐和灌丛以折叠的几何叶簇表达中远景。近景采用下文的分枝与叶片。修改单株前可将要改的网格设为单用户。
- 着色器从 Pigment 顶点色取色。导出实时格式时保留顶点色并检查背面和透光表现。预览脚本使用独立空场景，适合在单独的 Blender 进程中运行，例如 `blender -b --factory-startup -P flora/inspect_flora.py -- bloom 2`，结果在项目的 `.work/flora` 下。grove 和 ridge 两项需要 atlas/relief.npz。

## 水殿近区的树冠

[夏梢模块](sprays.py)保留原有树根、主干和木质侧枝。在每根侧枝的四个截面取中心线，沿梢头及部分枝段接出新枝。松、槐、枫各有九种共享枝簇。柳树在原有枝干上另接侧梢，旱柳和垂柳各用七种。网页按枝环取样生成远处的轮廓，Blender 漫游按母树位置管理松、槐、枫的可见性。

- [油松](https://www.conifers.org/pi/Pinus_tabuliformis.php)的侧枝平展，疏处可见一束双针。内层将相邻针束合并成带深裂口的小扇面。
- [国槐](https://plants.ces.ncsu.edu/plants/styphnolobium-japonicum/)用奇数羽状复叶。叶轴弯垂，成对小叶略有错位。小叶尺寸为中距离观看适度放大。
- 夏枫参照[元宝枫](https://plants.ces.ncsu.edu/plants/acer-truncatum/)的对生五裂叶。[旱柳](https://shflora.ibiodiversity.net/pages/Salix_matsudana.html)的侧梢向外伸展，[垂柳](https://shflora.ibiodiversity.net/pages/Salix_babylonica.html)的新枝明显下垂。枫的具体种类和每株树的枝形均属推演。

在园林场景完成原有植被装配后，执行以下两行。重复调用复用现有装配。需要重做时先运行 `sprays.remove()` 恢复原网格。导出网页时一起更新 `grove` 和 `life` 两个分区。不要焊接或重排共享枝簇的顶点。

```python
from flora import sprays
sprays.install()
```

复核树冠疏密时，松、槐、枫各取两株，在树的局部坐标下从三个水平方向发射平行射线。取树轴上方 5.85 米为中心，统计水平半径 3.8 米、垂直半径 3.3 米的椭圆内击中树干或叶片的比例。松由 48.5% 升至 66.9%，槐由 52.3% 升至 58.4%，枫由 45.7% 升至 57.2%。这一小样本只用于比较几何疏密，不代表历史植被实测值。

## 网页微风

`web/breeze.js` 只驱动水殿近区与西岸的部分实景网格。种植依据见上文和[西岸林下](../research/西岸林下.md)。风向、速度与弯曲幅度均为夏季微风的视觉推演。沿园内坐标正 X 偏向正 Y，主波传播约每秒 3.25 米，叠加较短的阵风和侧摆。位置错峰依据每株或每簇在园中的位置计算。

柳梢按枝条第一圈固定，再沿枝向下逐渐增加位移。每片柳叶跟随自己接入的枝段。青梗自根向上弯曲，花瓣、花丝和莲房共用梗顶位移。浮叶幅度较小。竹竿和岸草按出土高度弯曲，蒲棒跟随茎顶。带独立露珠与叶脉的第 32 集合保留静态，便于微距观察。

加载时用 `plantMotion(g,key,lo,hi)` 解析连续顶点组，写入每个顶点两个字节的弯曲幅度和时差。换用重新排序或焊接过的网格时须重新核对枝环、梗和叶片的编号。网页每帧调用 `breeze(秒数,是否启用)`，停用时恢复原始顶点位置。正常观察与水面反射共用时间。格物、拍照和影片出片可用 `breeze(0,false)` 关闭风动。此方法只改变实时显示的顶点，不更新静态阴影图、法线、碰撞或 Blender 原模型，也未模拟强风下的枝叶碰撞。

检查时可从南码头西看旧荷塘，在东南堤柳下仰看枝头，再转向西岸观察蒲穗。切入格物或拍照后，停留数秒，确认花头和柳梢停止摆动。退出后恢复浏览，再看柳根、粗枝和石块应继续静止。
