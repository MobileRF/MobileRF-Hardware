# MobileRF Hardware

[项目主页](https://github.com/MobileRF/MobileRF) · [固件与引脚](https://github.com/MobileRF/MobileRF-Firmware) · [Android](https://github.com/MobileRF/MobileRF-Android) · [iOS](https://github.com/MobileRF/MobileRF-iOS)

两种 ESP32-C3 与 CC1101 的硬件实现。第一次动手建议选择 **Rev D**，可用现成模块手工组装。下图为装配示意，未经实物量产验证。

| [Rev D · 模块底板](DIY/RevD) | [Rev C · 一体化工程样板](Pro/RevC) |
|---|---|
| ![Rev D 分解图](DIY/RevD/enclosure/Open.png) | ![Rev C 分解图](Pro/RevC/enclosure/Exploded.png) |
| SuperMini + E07-M1101D-SMA，34.54 × 24 mm | 顶面贴装，49 × 22 mm |
| [购物清单](DIY/RevD/manufacturing/Shopping.csv) · [装配图](DIY/RevD/manufacturing/Guide.png) · [外壳](DIY/RevD/enclosure/print) | [物料表](Pro/RevC/manufacturing/BOM.csv) · [贴片坐标](Pro/RevC/manufacturing/PickPlace.csv) · [外壳](Pro/RevC/enclosure/print) |

## 文件怎么用

- **改电路**　下载完整工程，用嘉立创 EDA 专业版打开对应版本 `source/` 下的 `.eprj3`，保留同级 pcb、sch 和 panel 目录。
- **打样**　先阅读对应版本 README。制板只提交 `manufacturing/` 中的 Gerber ZIP。Rev D 的手焊替代料和 J5/J6 安装方向以该版说明、BOM 和购物清单为准。Rev C 请使用随附的 CAM 文件，重新导出后必须核对锡膏开口。
- **打印**　使用同一版本的 `enclosure/print/`。3MF 已包含多件，使用 STL 时按需分别打印。Rev D 使用加强盖 R，Rev C 的两款上盖二选一。
- **改外壳**　编辑 `enclosure/MobileRF.sculta`，设置 SCULTA 指向可执行文件，运行 `uv run --with cadquery-ocp-novtk --with trimesh --with manifold3d python build.py`。也可导入随附的 Enclosure.step。

## 验证与许可

两个版本均保留了设计检查说明。首件仍需核对供电、机械配合、天线及射频性能。请先小批验证。问题反馈请附硬件修订号和实测条件。

MobileRF 原创电路、PCB 与结构设计按 [CERN-OHL-S-2.0](LICENSE) 发布。源文件位置为 https://github.com/MobileRF/MobileRF-Hardware 。工程内引用的第三方元件库、封装和商标归各自权利人，保留原始来源标识。
