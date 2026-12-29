<template>
  <div class="app-shell">
    <header class="topbar">
      <span class="brand" aria-hidden="true">
        <svg viewBox="0 0 28 28">
          <rect width="28" height="28" rx="7" />
          <path d="M8 9h12M8 14h6M8 19h4m4-1.5 2.5 2.5 4-5" />
        </svg>
      </span>
    </header>

    <main class="workspace">
      <div class="intro">
        <h1>Разбор встречи</h1>
        <p>Вставьте расшифровку и получите резюме, задачи и ответственных.</p>
      </div>

      <div class="workbench">
        <section class="input-panel" aria-labelledby="input-title">
          <div class="panel-heading">
            <h2 id="input-title"><label for="transcript">Расшифровка</label></h2>
            <button class="link-button" type="button" :disabled="isLoading" @click="useSample">
              Вставить пример
            </button>
          </div>

          <textarea
            id="transcript"
            v-model="transcript"
            :readonly="isLoading"
            :aria-invalid="Boolean(inputError) || isOverLimit"
            aria-describedby="input-error transcript-count"
            placeholder="Например: «Аня подготовит макет, Борис проверит форму…»"
            @keydown.ctrl.enter="createSummary"
            @keydown.meta.enter="createSummary"
          ></textarea>

          <div class="editor-meta">
            <p id="input-error" class="input-error" role="alert">{{ inputError }}</p>
            <span id="transcript-count" class="character-count" :class="{ 'is-over': isOverLimit }">
              {{ characterCount.toLocaleString('ru-RU') }} / {{ MAX_LENGTH.toLocaleString('ru-RU') }}
            </span>
          </div>

          <div class="actions">
            <button class="primary-button" type="button" :disabled="isLoading" @click="createSummary">
              {{ isLoading ? 'Готовим сводку…' : 'Подготовить сводку' }}
            </button>
            <button
              class="link-button is-muted"
              type="button"
              :disabled="isLoading || (!transcript && !summary)"
              @click="clearAll"
            >
              Очистить
            </button>
          </div>
        </section>

        <ResultPanel
          :summary="summary"
          :loading="isLoading"
          :error="requestError"
          @retry="createSummary"
        />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import ResultPanel from './components/ResultPanel.vue'

const SAMPLE_TRANSCRIPT = `Договорились выпустить первую версию в пятницу. Аня подготовит макет, Борис проверит форму. На следующей неделе команда соберётся, чтобы посмотреть на результаты тестирования.`
const MAX_LENGTH = 100000
const REQUEST_TIMEOUT_MS = 60000
const API_URL = (import.meta.env.VITE_API_URL ?? '').replace(/\/$/, '')

const transcript = ref('')
const summary = ref(null)
// проверим, есть ли проблема с текстом до его отправки
const inputError = ref('')
// проверим все ли хорошо при обработке на бэкенде
const requestError = ref('')
const isLoading = ref(false)

const characterCount = computed(() => transcript.value.length)
const isOverLimit = computed(() => characterCount.value > MAX_LENGTH)

// меняем ошибку сразу после изменения
watch(transcript, () => {
  inputError.value = ''
})

function useSample() {
  transcript.value = SAMPLE_TRANSCRIPT
}

function clearAll() {
  transcript.value = ''
  summary.value = null
  inputError.value = ''
  requestError.value = ''
}

function validate() {
  if (!transcript.value.trim()) return 'Добавьте текст встречи, чтобы подготовить сводку.'
  if (isOverLimit.value) return `Сократите текст до ${MAX_LENGTH.toLocaleString('ru-RU')} символов.`
  return ''
}

async function createSummary() {
  if (isLoading.value) return

  inputError.value = validate()
  if (inputError.value) return

  requestError.value = ''
  summary.value = null
  isLoading.value = true

  try {
    const response = await fetch(`${API_URL}/api/summarize`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: transcript.value }),
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    })

    const payload = await response.json().catch(() => null)

    if (!response.ok) {
      const detail = typeof payload?.detail === 'string' ? payload.detail : ''
      throw new Error(detail || 'Не удалось обработать встречу.')
    }

    if (typeof payload?.summary !== 'string' || !Array.isArray(payload.tasks)) {
      throw new Error('Сервер прислал ответ в неожиданном формате.')
    }

    summary.value = payload
  } catch (error) {
    if (error.name === 'TimeoutError') {
      requestError.value = 'Сервер слишком долго не отвечает.'
    } else if (error instanceof TypeError) {
      requestError.value = 'Нет связи с сервером. Проверьте подключение.'
    } else {
      requestError.value = error.message
    }
  } finally {
    isLoading.value = false
  }
}
</script>