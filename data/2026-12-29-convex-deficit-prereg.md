# 预注册：凸亏缺口径复核填角机制实测（2026-12-29，跑主实验前冻结）

承接选题池待写第 53 条与 2026-12-21 篇 §5 未解问题：该篇实测闭运算填角交互项 close_int 随桥径 rc 单调下降（中位数 31→7.5），事后解释为「桥盘越大、颈部凹角先被桥盘自己填平，留给闭运算的反而越少」；开运算交互恒正的事后解释为「合并体比单独小轮廓更耐开运算腐蚀」。两条机制均未被直接测量。本轮量组合掩膜的凸包亏缺与颈部凹角几何，独立验证第一条解释，并把 close_int 与凸亏缺变化逐格对账；第二条解释只做像素分区旁证（开运算删像素的位置分布），不下定论。

## 台架与口径（与 2026-12-21 篇逐字同构）
- 花苞-花苞对称对，r ∈ {11,12,13,14}；桥径 rc ∈ {6,8,10,12,14,16,18}；边到边间距 G ∈ {8,16,24}；每格 6 重复（背景种子 7001–7006、方向轮转、中点抖动只由 (G, rep) 决定）。全因子 504 次试验，渲染、种子、绘制顺序、检测器参数（min_area=120、bloom_area_min=900、核 7，CLOSE 后 OPEN）与 2026-12-21 篇 bench 逐字相同，使 close_int / open_int / overlap / merged_both 可与该篇原始数据逐试验对账复刻。
- 每试验四份渲染（组合、A 单独、B 单独、桥单独），每份记录 raw / close / open 三阶段掩膜。

## 新增测量（本轮定义，跑数前冻结）
- 凸包亏缺 deficit(mask)：取掩膜全部外部轮廓点的凸包，填充凸包得 hull 掩膜，deficit = hull 像素数 − mask 像素数（像素口径，无 contourArea 近似）。组合图记 deficit_raw、deficit_close、deficit_open；三份单独图记各自 deficit_raw，alone_def_sum 为三者之和。
- 亏缺减少量 deficit_drop = deficit_raw − deficit_close（组合图，CLOSE 阶段）。
- CLOSE 新增像素定位：added_close = close 掩膜中 raw 没有的像素；inside_frac = 其中落在 raw 凸包内的像素占比。
- 颈部凹角几何：组合 raw 掩膜最大轮廓（仅当 raw 连通域数 =1 时定义）的 convexityDefects：缺陷数 n_def、深度和 sum_depth、最大深度 max_depth（单位 px，OpenCV 深度值 /256）。
- 开运算旁证：OPEN 阶段组合图被删像素 removed_open 落在 close 凸包亏缺区（hull_close − close 掩膜）内的占比 removed_in_deficit_frac。
- 主分析集：全合并（merged_both）试验，与前篇同口径；未合并试验只记账不进主统计。

## 预注册预测（跑数前写死，错了照实报）
- P1（桥盘自填·亏缺侧）：全合并试验按 rc 分组的 deficit_raw 中位数随 rc 单调不增（至多 1 次回升）。
- P2（桥盘自填·单独对照）：deficit_raw / alone_def_sum 的合池中位数在 rc=6 时 >2、在 rc=18 时 <1.5——小桥时组合亏缺远大于三者各自亏缺之和（颈部是组合才有的几何），大桥时桥盘自填使组合亏缺回落到与单独之和同量级。
- P3（填角对账）：close_int 与 deficit_drop 的 Spearman ρ ≥ 0.85（合池，全合并集）；且 deficit_drop / cd_comb（组合图 CLOSE 增量）的合池中位数落在 0.5–1.5 之间——闭运算填的像素大体就是亏缺减少的像素。
- P4（新增像素定位）：added_close 落在 raw 凸包内的合池像素占比 ≥80%。
- P5（颈部几何）：raw 连通域数 =1 的全合并试验中，sum_depth 按 rc 分组中位数随 rc 单调不增（至多 1 次回升），且 n_def 合池中位数 ≤3（两处颈部各一主缺陷）。
- P6（间距侧同向）：deficit_raw 按 G 分组中位数随 G 单调不减（8<16<24 方向），与前篇 close_int 随 G 增大而涨同向——同一「刚搭上」状态的两个读数。
- P7（复刻锚）：本轮 close_int / open_int / overlap / merged_both 与 2026-12-21 篇 bench 原始数据逐试验全等（504/504）。

## 纪律
因子表、新测量定义与预测在跑数前冻结；预测未中逐条正文认账。结论只对本模拟器与本管线口径成立。凸亏缺是全局几何量，含花瓣自身凹凸，不等于颈部凹角的纯量——文中须以 alone 对照与缺陷定位两路证据限定其解释范围。
