<template>
  <div class="app">
    <div class="card">
      <!-- Header -->
      <div class="header">
        <span class="logo">🍅</span>
        <h1>番茄时钟</h1>
      </div>

      <!-- Mode badge -->
      <div class="mode-badge" :style="{ background: modeColor + '22', color: modeColor }">
        {{ modeText }}
      </div>

      <!-- Timer -->
      <div class="timer-ring">
        <svg viewBox="0 0 180 180" class="ring-svg">
          <circle cx="90" cy="90" r="80" fill="none" stroke="#333" stroke-width="6" />
          <circle
            cx="90" cy="90" r="80" fill="none"
            :stroke="modeColor"
            stroke-width="6"
            stroke-linecap="round"
            :stroke-dasharray="2 * Math.PI * 80"
            :stroke-dashoffset="2 * Math.PI * 80 * (1 - progress / 100)"
            class="ring-progress"
            transform="rotate(-90 90 90)"
          />
        </svg>
        <div class="timer-text" :style="{ color: modeColor }">
          {{ displayTime }}
        </div>
      </div>

      <!-- Controls -->
      <div class="controls">
        <button class="btn btn-primary" :class="{ running }" @click="toggleStart">
          <span class="btn-icon">{{ running ? '⏸' : '▶' }}</span>
          {{ running ? '暂停' : '开始' }}
        </button>
        <button class="btn btn-ghost" @click="resetTimer">
          <span class="btn-icon">⟳</span> 重置
        </button>
        <button class="btn btn-ghost" @click="skipPhase">
          <span class="btn-icon">⏭</span> 跳过
        </button>
      </div>

      <!-- Stats -->
      <div class="stats">
        <div class="stat">
          <span class="stat-value">{{ currentCycle + 1 }}</span>
          <span class="stat-label">当前轮次</span>
        </div>
        <div class="stat-divider" />
        <div class="stat">
          <span class="stat-value">{{ config.long_break_interval }}</span>
          <span class="stat-label">长休间隔</span>
        </div>
        <div class="stat-divider" />
        <div class="stat">
          <span class="stat-value">{{ completedSessions }}</span>
          <span class="stat-label">已完成</span>
        </div>
      </div>

      <!-- Settings -->
      <div class="settings">
        <div class="settings-header" @click="showSettings = !showSettings">
          <span class="settings-icon">⚙</span>
          <span>设置</span>
          <span class="chevron" :class="{ open: showSettings }">▾</span>
        </div>
        <transition name="slide">
          <div v-if="showSettings" class="settings-body">
            <div class="setting-item">
              <label>工作时长</label>
              <div class="setting-control">
                <button class="spin-btn" @click="adjust('work', -1)">−</button>
                <span class="spin-value">{{ config.work }}</span>
                <button class="spin-btn" @click="adjust('work', 1)">+</button>
                <span class="unit">分</span>
              </div>
            </div>
            <div class="setting-item">
              <label>短休息</label>
              <div class="setting-control">
                <button class="spin-btn" @click="adjust('short_break', -1)">−</button>
                <span class="spin-value">{{ config.short_break }}</span>
                <button class="spin-btn" @click="adjust('short_break', 1)">+</button>
                <span class="unit">分</span>
              </div>
            </div>
            <div class="setting-item">
              <label>长休息</label>
              <div class="setting-control">
                <button class="spin-btn" @click="adjust('long_break', -1)">−</button>
                <span class="spin-value">{{ config.long_break }}</span>
                <button class="spin-btn" @click="adjust('long_break', 1)">+</button>
                <span class="unit">分</span>
              </div>
            </div>
            <div class="setting-item">
              <label>长休间隔</label>
              <div class="setting-control">
                <button class="spin-btn" @click="adjust('long_break_interval', -1)">−</button>
                <span class="spin-value">{{ config.long_break_interval }}</span>
                <button class="spin-btn" @click="adjust('long_break_interval', 1)">+</button>
                <span class="unit">轮</span>
              </div>
            </div>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useTimer } from './composables/useTimer'

const {
  config,
  running,
  displayTime,
  progress,
  modeText,
  modeColor,
  completedSessions,
  currentCycle,
  toggleStart,
  resetTimer,
  skipPhase,
  updateConfig,
} = useTimer()

const showSettings = ref(false)

function adjust(key, delta) {
  const limits = { work: [1, 180], short_break: [1, 60], long_break: [1, 120], long_break_interval: [1, 20] }
  const [min, max] = limits[key]
  const next = Math.min(max, Math.max(min, config[key] + delta))
  if (next !== config[key]) {
    updateConfig(key, next)
  }
}
</script>

<style>
* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, system-ui, sans-serif;
  background: linear-gradient(145deg, #161618 0%, #1c1c1f 100%);
  color: #e8e8e8;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
}

.app {
  width: 380px;
  padding: 20px;
}

/* Card */
.card {
  background: rgba(40, 40, 44, 0.85);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.06);
  border-radius: 24px;
  padding: 32px 28px;
}

/* Header */
.header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 8px;
}
.logo { font-size: 24px; }
.header h1 {
  font-size: 20px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

/* Mode badge */
.mode-badge {
  display: inline-block;
  margin: 0 auto 20px;
  padding: 4px 16px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  text-align: center;
  width: fit-content;
  position: relative;
  left: 50%;
  transform: translateX(-50%);
  transition: all 0.3s;
}

/* Timer ring */
.timer-ring {
  position: relative;
  width: 200px;
  height: 200px;
  margin: 0 auto 24px;
}
.ring-svg { width: 100%; height: 100%; }
.ring-progress {
  transition: stroke-dashoffset 0.3s ease;
}
.timer-text {
  position: absolute;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  letter-spacing: 1px;
  transition: color 0.4s;
}

/* Controls */
.controls {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
}
.btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  padding: 10px 0;
  border: none;
  border-radius: 12px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}
.btn-icon { font-size: 16px; }
.btn-primary {
  background: #4a6cf7;
  color: #fff;
}
.btn-primary:hover { background: #5a7cf7; }
.btn-primary.running {
  background: #f59e0b;
}
.btn-primary.running:hover { background: #fbbf24; }
.btn-ghost {
  background: rgba(255, 255, 255, 0.06);
  color: #bbb;
}
.btn-ghost:hover { background: rgba(255, 255, 255, 0.12); color: #fff; }

/* Stats */
.stats {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  margin-bottom: 20px;
  padding: 14px 0;
  background: rgba(0, 0, 0, 0.2);
  border-radius: 14px;
}
.stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}
.stat-value {
  font-size: 18px;
  font-weight: 700;
  color: #e8e8e8;
}
.stat-label {
  font-size: 11px;
  color: #777;
}
.stat-divider {
  width: 1px;
  height: 28px;
  background: rgba(255, 255, 255, 0.08);
}

/* Settings */
.settings {
  border-top: 1px solid rgba(255, 255, 255, 0.06);
  padding-top: 14px;
}
.settings-header {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: #999;
  cursor: pointer;
  user-select: none;
  transition: color 0.2s;
}
.settings-header:hover { color: #ccc; }
.settings-icon { font-size: 15px; }
.chevron {
  margin-left: auto;
  font-size: 10px;
  transition: transform 0.2s;
}
.chevron.open { transform: rotate(180deg); }

.settings-body {
  padding-top: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.setting-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.setting-item label {
  font-size: 13px;
  color: #aaa;
}
.setting-control {
  display: flex;
  align-items: center;
  gap: 8px;
}
.spin-btn {
  width: 28px;
  height: 28px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.04);
  color: #ccc;
  font-size: 16px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.15s;
}
.spin-btn:hover {
  background: rgba(255, 255, 255, 0.12);
  border-color: rgba(255, 255, 255, 0.2);
}
.spin-value {
  width: 28px;
  text-align: center;
  font-size: 15px;
  font-weight: 600;
  color: #e8e8e8;
  font-variant-numeric: tabular-nums;
}
.unit {
  font-size: 12px;
  color: #666;
}

/* Settings slide transition */
.slide-enter-active, .slide-leave-active {
  transition: all 0.2s ease;
  overflow: hidden;
}
.slide-enter-from, .slide-leave-to {
  opacity: 0;
  max-height: 0;
  padding-top: 0;
}
.slide-enter-to, .slide-leave-from {
  opacity: 1;
  max-height: 300px;
}
</style>
