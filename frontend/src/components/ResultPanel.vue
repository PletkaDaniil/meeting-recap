<template>
  <section class="result-panel" aria-labelledby="result-title" aria-live="polite" :aria-busy="loading">
    <div class="panel-heading">
      <h2 id="result-title">Сводка</h2>
      <button v-if="summary" class="link-button" type="button" @click="copy">{{ copyLabel }}</button>
    </div>

    <div v-if="loading" class="placeholder">
      <PageIllustration animated />
      <h3>Читаем расшифровку</h3>
      <p>Обычно это занимает несколько секунд.</p>
    </div>

    <div v-else-if="error" class="placeholder">
      <h3>Сводку подготовить не удалось</h3>
      <p>{{ error }} Ваш текст остался без изменений.</p>
      <button class="secondary-button" type="button" @click="$emit('retry')">Повторить</button>
    </div>

    <div v-else-if="summary" class="result">
      <h3>Краткое резюме</h3>
      <p class="summary-text">{{ summary.summary }}</p>

      <h3>Задачи</h3>
      <p v-if="!summary.tasks.length" class="no-tasks">На встрече задачи не обсуждали.</p>
      <ul v-else class="task-list">
        <li v-for="(task, index) in summary.tasks" :key="index">
          <p class="task-title">{{ task.title }}</p>
          <dl v-if="task.assignee || task.deadline" class="task-meta">
            <div v-if="task.assignee">
              <dt>Кто</dt>
              <dd>{{ task.assignee }}</dd>
            </div>
            <div v-if="task.deadline">
              <dt>Срок</dt>
              <dd>{{ task.deadline }}</dd>
            </div>
          </dl>
          <blockquote v-if="task.quote">«{{ task.quote }}»</blockquote>
        </li>
      </ul>
    </div>

    <div v-else class="placeholder">
      <PageIllustration />
      <h3>Здесь появится сводка</h3>
      <p>Короткое резюме встречи и список поставленных задач.</p>
    </div>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue'
import PageIllustration from './PageIllustration.vue'

const props = defineProps({
  summary: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
})

defineEmits(['retry'])

const copyLabel = ref('Скопировать')

watch(() => props.summary, () => {
  copyLabel.value = 'Скопировать'
})

function toPlainText({ summary, tasks }) {
  const lines = tasks.map((task) => {
    const details = [task.assignee, task.deadline].filter(Boolean).join(', ')
    return details ? `- ${task.title} (${details})` : `- ${task.title}`
  })

  return [
    'Резюме встречи',
    summary,
    '',
    'Задачи',
    ...(lines.length ? lines : ['На встрече задачи не обсуждали.']),
  ].join('\n')
}

async function copy() {
  try {
    await navigator.clipboard.writeText(toPlainText(props.summary))
    copyLabel.value = 'Скопировано'
  } catch {
    copyLabel.value = 'Не получилось скопировать'
  }
}
</script>