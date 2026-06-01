# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Global Rules

- **始终使用中文回答** — 无论用户用什么语言提问，所有回复必须用中文。

## Project Overview

桌面番茄时钟 (Desktop Pomodoro Timer) — 基于 Python tkinter 的桌面应用。

## Architecture

Single-file application (`main.py`) with a `TomatoTimer` class:

- **`TomatoTimer.__init__`** — 初始化 tkinter 窗口、加载配置、创建 UI
- **`_init_ui`** — 构建所有 UI 控件（计时器显示、进度条、按钮、设置面板）
- **`_tick`** — 后台线程循环，每秒约 5 次递减计时，通过 `root.after(0, ...)` 更新 UI
- **`update_display`** — 刷新计时器、进度条、模式标签、轮次信息
- **`on_timer_complete`** — 计时结束触发：工作完成进入休息，休息结束进入工作，自动轮换长/短休息
- **`load_config` / `save_config`** — 读写 `config.json`，支持设置持久化

### Timer Modes
- `work` (默认 25min) — 红色主题
- `short_break` (默认 5min) — 绿色主题
- `long_break` (默认 15min) — 绿色主题，每 N 个番茄轮换一次

## How to Run

```bash
py main.py
```

或双击 `启动番茄时钟.bat`。
