# 长春师范大学长吉校区 · 主楼左侧转雪 · 80 秒全校巡游

双击 [index.html](index.html)，在顶部点击 **全校巡游**。可调速、暂停、继续、重播、退出，H 键切换仪表。

[最后一镜](comparison/triangle-video.jpg) · [分区和天气触发图](comparison/full-tour-map.png) · [浏览器俯视](comparison/final-nadir.jpg)

## 本轮更改

[南门校名](comparison/south-name.jpg) · [转雪过程](comparison/left-snow.jpg)

全校巡游在尚德广场面向主楼时的左侧开始下雪。触发点沿原路线提前约 54 米，下雪强度随接下来的 31 米平滑增加。弘毅堂转雨位置不变。

## 沿用的场景和录像设置

- 按用户现场说明，将外围的东环城路、东荣大路、长吉北线在模型中简化为三个直边，交角处内外边线分别相交，共用顶点。道路宽度、角点和车辆布置为场景近似，未经实测。查看 [西北角](comparison/new-loopNW.png)、[东北角](comparison/new-loopNE.png)、[西南角](comparison/new-loopSW.png)。
- [大小球场](comparison/new-sportsTop.png) 共用一条边，草坪组成一个矩形。[接缝](comparison/new-pitchJoin.png) 上没有树、隔栏或道路。大场保留跑道和看台。
- [尚德广场](comparison/new-asphaltSquare.png)、[六七舍间空地](comparison/new-asphaltYard.png)、停车位和原水泥硬地沿用道路沥青材质。红砖人行道、五舍石子路、木栈道、台阶和运动场地保留各自材质。用 Blender 制作 [25 辆停放车辆](comparison/new-cars.png)，带碰撞，无自动行驶。
- 沿用原手动飞行控制与完整路线。视频取自网页三维画面，保留南门石墙原有中英文校名，隐藏仪表和其他文字，按距离变速逐帧输出。75 秒飞行，5 秒正俯视。网页正常巡游用时更长，想慢看细节可以选择 1 倍速。开阔路段和最后爬升仍有加速。

## 参考视频与路线设计

用户上传视频 `3c689c24d40b6495078923876f29ef9d.mp4` 是浙大紫金港校区的 Blender 演示。以下时间按收到的视频文件计算。

|时间|观察到的运镜|在长吉校区的应用|
|---|---|---|
|00:00–00:04|校门鸟瞰，逐步降向入口，抬眼看进校道路。|南门起飞慢，入口前短暂低飞。|
|00:04–00:08|开阔路段加速，掠过草坪后偏航，靠楼转弯有侧倾。|沿求索大道加速，再减速进入广场与教学区。|
|00:09–00:14|越过绿地后降低贴近水面，再抬升交代岸线和建筑。|翠柳湖的低空掠水和出湖抬升。|
|00:16–00:22|镜头朝向出弯方向，回正后带出门廊和台阶。|主楼左侧和弘毅堂入口留出减速观察段。|

## 分区清单

|顺序|覆盖区域|观看方式|
|---|---|---|
|1|南门、求索大道、两侧树林栈道|从校门外慢速进入，沿大道升高，带到两侧林带和栈道。|
|2|求索广场、旧图书馆、文科楼|从广场边进入，转向旧馆和教学区。|
|3|五舍底商、东区球场、一至四舍、东北边缘|沿五舍西侧低飞看首层，随后抬升观察球场、宿舍和校园边缘。|
|4|敦品阁、六七舍、六舍东南底商|敦品阁由西南侧观察，沿六舍侧路减速，抬升看六七舍通道。|
|5|体育馆、看台、田径场、大小足球场、北侧侧路|从看台外侧进入运动区，沿球场间方向飞过，由西北侧离场。|
|6|西侧教学楼、翠柳湖、木亭和柳树林|掠过教学区后沿湖边降低，靠近喷泉与亭子。|
|7|尚德广场与主楼左侧|沿广场减速侧飞，面向主楼时从左侧开始转雪，经过正门时能看到飘雪。|
|8|新图书馆、长师会堂、美术学院、南侧教学楼|沿西侧绕过新馆，抬升看南侧院系及支路。|
|9|西侧宿舍、西门、校园边缘和铁轨|沿宿舍西侧低飞，正面看西门，从上方观察铁轨。|
|10|弘毅堂和附近教学区|贴近东南侧入口减速，摆过立面后逐步转雨。|
|11|雨中返航|沿尚德广场从西向东减速横移，镜头跟随主楼正面，带入门厅和台阶。|
|12|校园中心正上方|连续升高，转为正俯视，并保持 5 秒。|


## 验收记录

|检查|结果|
|---|---|
|[导出模型](comparison/triangle-audit.json)|对网页中实际加载的 GLB 校验，三条直路共 6 个三角面，内外边界共 6 个角点。21,768 个中心及两侧采样点都在路面上。|
|[场景检查](comparison/probe.json)|65 段道路共 67,075 次检查。两侧砖红人行道、旧硬地、球场接缝材质抽检通过。|
|[巡游](comparison/full-tour-tests.json) 与 [路径](comparison/route-probe.json)|浏览器固定步进检查横屏 1 倍、模拟竖屏 1.5 倍，路线另检 2 倍。经过 12 区，主楼左侧转雪，弘毅堂转雨，雨中再回主楼。路线碰撞扫描无报错，尚德广场 72 点均为道路材质。|
|[实时播放](comparison/browser-live.json)|Edge 离线 2 倍巡游。逐段帧时间见记录，录制与测试并行，结果仅供参考。|
|[操作检查](comparison/tests.json)|暂停、继续、重播从晴天开始、退出后 W 键接管、手动碰撞重置、小地图、旧路线和天气切换通过。未测实体手机及其他显卡。碰撞扫描不能保证每片树叶都留有间距。|
|[视频校验](film/decoded.json)|1920 × 1080，30 帧每秒，共 2400 帧。按帧检查亮度、轨迹单调性、天气顺序以及最后 150 帧机位和角度。|

## 文件与复建

从 GitHub 提取或克隆仓库后，用 Edge 或 Chrome 打开 index.html 即可离线使用。实拍与地图参考图在本地项目内保存，仓库附参考来源和核对记录。

[Blender 基础场景](source/base.blend) · [精模](models/campus/detail.blend) · [网页 GLB](models/campus/campus.glb) · [原项目参考资料](assets/references/reference.md) · [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

在 source 中使用 Blender 5.3 后台执行 build.py、refine.py（参数 -- full detail），再运行 python pack.py。用 python verify_loop.py 校验网页内嵌模型和三条直路。测试需要 Edge、Node 和 Playwright。依次执行 node tour_probe.cjs、node tour_record.cjs - test、node tour_live.cjs、node accept.cjs。路线保存在 campusTour.json。短片使用 node tour_record.cjs <ffmpeg.exe> short，视频检查使用 python verify_take.py <ffmpeg.exe>。

## 许可

- 项目原创代码及其配套文档采用 [MIT 许可证](LICENSE)。
- Three.js 随附[原许可证](source/vendor/LICENSE)。OpenStreetMap 数据及其衍生数据库遵循 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)，地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。
- Blender 场景、三维模型、纹理、截图和校名标识不在本次 MIT 授权范围内。第三方资料按各自的授权条款使用。
