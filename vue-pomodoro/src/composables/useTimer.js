import { ref, computed, watch } from 'vue'

const STORAGE_KEY = 'vue-pomodoro-config'

const DEFAULT_CONFIG = {
  work: 25,
  short_break: 5,
  long_break: 15,
  long_break_interval: 4,
}

function loadConfig() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    return raw ? { ...DEFAULT_CONFIG, ...JSON.parse(raw) } : { ...DEFAULT_CONFIG }
  } catch {
    return { ...DEFAULT_CONFIG }
  }
}

function saveConfig(config) {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(config))
}

export function useTimer() {
  const config = ref(loadConfig())

  const mode = ref('work') // work | short_break | long_break
  const remaining = ref(config.value.work * 60)
  const running = ref(false)
  const completedSessions = ref(0)
  const currentCycle = ref(0)

  let tickTimer = null

  const modeNames = {
    work: '🎯 工作中',
    short_break: '☕ 短休息',
    long_break: '🎉 长休息',
  }

  const modeColors = {
    work: '#ff6b6b',
    short_break: '#51cf66',
    long_break: '#69db7c',
  }

  const total = computed(() => config.value[mode.value] * 60)
  const progress = computed(() =>
    total.value > 0 ? ((total.value - remaining.value) / total.value) * 100 : 0
  )
  const displayTime = computed(() => {
    const m = Math.floor(remaining.value / 60)
    const s = Math.floor(remaining.value % 60)
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  })
  const modeText = computed(() => modeNames[mode.value])
  const modeColor = computed(() => modeColors[mode.value])
  const sessionText = computed(
    () => `当前轮次: ${currentCycle.value + 1} / ${config.value.long_break_interval}`
  )
  const completedText = computed(() => `已完成: ${completedSessions.value} 个番茄`)

  function tick() {
    if (!running.value || remaining.value <= 0) return
    remaining.value = Math.max(0, remaining.value - 0.2)
    tickTimer = requestAnimationFrame(tick)
  }

  function startTimer() {
    if (remaining.value <= 0) resetTimer()
    running.value = true
    tickTimer = requestAnimationFrame(tick)
  }

  function pauseTimer() {
    running.value = false
    if (tickTimer) cancelAnimationFrame(tickTimer)
  }

  function toggleStart() {
    running.value ? pauseTimer() : startTimer()
  }

  function resetTimer() {
    running.value = false
    if (tickTimer) cancelAnimationFrame(tickTimer)
    remaining.value = config.value[mode.value] * 60
  }

  function skipPhase() {
    running.value = false
    if (tickTimer) cancelAnimationFrame(tickTimer)
    onTimerComplete(true)
  }

  function playNotification() {
    try {
      const ctx = new (window.AudioContext || window.webkitAudioContext)()
      if (ctx.state === 'suspended') ctx.resume()

      const notes = [800, 1000, 1200]
      notes.forEach((freq, i) => {
        const osc = ctx.createOscillator()
        const gain = ctx.createGain()
        osc.connect(gain)
        gain.connect(ctx.destination)
        osc.frequency.value = freq
        osc.type = 'sine'
        gain.gain.setValueAtTime(0.3, ctx.currentTime + i * 0.2)
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + i * 0.2 + 0.15)
        osc.start(ctx.currentTime + i * 0.2)
        osc.stop(ctx.currentTime + i * 0.2 + 0.15)
      })
    } catch {
      // Audio not available
    }
  }

  function notifyUser(title, message) {
    if (Notification.permission === 'granted') {
      new Notification(title, { body: message })
    } else if (Notification.permission === 'default') {
      Notification.requestPermission()
    }
  }

  function onTimerComplete(silent = false) {
    if (!silent) {
      playNotification()
    }

    if (mode.value === 'work') {
      completedSessions.value++
      currentCycle.value++

      const msg =
        currentCycle.value >= config.value.long_break_interval
          ? '🎉 工作完成！开始长休息吧！'
          : '✅ 番茄完成！休息一下吧！'

      if (currentCycle.value >= config.value.long_break_interval) {
        mode.value = 'long_break'
        currentCycle.value = 0
      } else {
        mode.value = 'short_break'
      }

      remaining.value = config.value[mode.value] * 60
      if (!silent) {
        notifyUser('番茄时钟', msg)
      }
    } else {
      mode.value = 'work'
      remaining.value = config.value.work * 60
      if (!silent) {
        notifyUser('番茄时钟', '休息结束，继续工作！')
      }
    }
  }

  function updateConfig(key, value) {
    config.value[key] = value
    saveConfig(config.value)
    if (!running.value) {
      remaining.value = config.value[mode.value] * 60
    }
  }

  function checkTimerComplete() {
    if (running.value && remaining.value <= 0) {
      running.value = false
      if (tickTimer) cancelAnimationFrame(tickTimer)
      onTimerComplete(false)
    }
  }

  // Watch for timer completion
  watch(remaining, (val) => {
    if (running.value && val <= 0) {
      checkTimerComplete()
    }
  })

  return {
    // State
    config,
    mode,
    remaining,
    running,
    completedSessions,
    currentCycle,
    // Computed
    displayTime,
    progress,
    modeText,
    modeColor,
    sessionText,
    completedText,
    // Actions
    toggleStart,
    resetTimer,
    skipPhase,
    updateConfig,
  }
}
