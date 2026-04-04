# 坦克大战游戏

经典2D坦克大战游戏，使用Python和Pygame开发。

## 游戏特性

- 单人模式和双人模式
- AI敌人生成
- 随机地图生成（砖墙、钢板、水域）
- 得分系统和关卡系统
- 本地最高分记录

## 控制说明

### 玩家1（绿色坦克）
- W: 向上移动
- A: 向左移动
- S: 向下移动
- D: 向右移动
- 空格键: 发射子弹

### 玩家2（蓝色坦克，双人模式）
- ↑: 向上移动
- ←: 向左移动
- ↓: 向下移动
- →: 向右移动
- 回车键: 发射子弹

### 其他控制
- P: 暂停/继续游戏
- R: 返回主菜单（游戏结束或关卡完成后）

## 游戏规则

- 消灭敌方坦克得100分
- 摧毁砖墙得10分
- 消灭所有敌方坦克进入下一关
- 关卡难度递增（敌人数量增多、速度加快）
- 玩家坦克被击中会损失生命，生命耗尽游戏结束

## 项目结构

```
tank_war/
├── tank_main.py          # 游戏主入口
├── tank_player.py        # 玩家坦克模块
├── tank_ai.py            # AI坦克模块
├── tank_map.py           # 地图模块
├── tank_resources.py     # 资源管理模块
├── tank_utils.py         # 通用工具模块
├── generate_images.py    # 生成游戏图片资源
├── resources/
│   ├── config/
│   │   └── default_config.yaml  # 默认配置文件
│   ├── images/           # 图片资源目录
│   └── sounds/           # 音效资源目录
└── data/
    └── high_score.txt    # 最高分记录
```

## 运行游戏

### 安装依赖（可选）
```bash
pip install pygame pyyaml
```

注意：游戏已内置配置，如果没有安装pyyaml也能正常运行。

### 生成图片资源（已完成）
```bash
python generate_images.py
```

### 启动游戏
```bash
cd tank_war
python tank_main.py
```

## 配置说明

游戏配置文件位于 `resources/config/default_config.yaml`，可自定义：
- 游戏窗口大小和FPS
- 玩家坦克速度、子弹速度、冷却时间
- AI敌人速度、数量、难度
- 关卡递增参数
- 得分规则
