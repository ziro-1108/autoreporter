<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import {
  AlertTriangle,
  CalendarDays,
  Check,
  FileSpreadsheet,
  FileText,
  LoaderCircle,
  MoreHorizontal,
  Trash2,
} from '@lucide/vue'

const props = defineProps({ job: { type: Object, required: true } })
const emit = defineEmits(['upload', 'delete'])
const menuOpen = ref(false)

function closeMenu() {
  menuOpen.value = false
}

onMounted(() => document.addEventListener('click', closeMenu))
onBeforeUnmount(() => document.removeEventListener('click', closeMenu))

function dateLabel(value) {
  return new Intl.DateTimeFormat('ko-KR', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(new Date(value))
}

function fileClick(event, kind) {
  const state = props.job[`${kind}_state`]
  if (state === 'error') {
    event.preventDefault()
    emit('upload', kind)
  }
  if (state !== 'ready' && state !== 'error') event.preventDefault()
}

function fileLabel(kind) {
  const names = { excel: 'Excel', report: 'Report' }
  const state = props.job[`${kind}_state`]
  const states = { ready: '다운로드', processing: '생성 중', error: '오류 · 업로드', unavailable: '미등록' }
  return `${names[kind]} ${states[state] || state}`
}
</script>

<template>
  <article class="report-card" :class="`status-${job.status}`">
    <div class="card-topline">
      <span class="job-status" :class="job.status">
        <LoaderCircle v-if="job.status === 'processing'" class="spinning" :size="13" />
        <AlertTriangle v-else-if="['error', 'partial_error'].includes(job.status)" :size="13" />
        <Check v-else :size="13" />
        {{ job.status === 'processing' ? '생성 중' : job.status === 'success' ? '생성 완료' : '확인 필요' }}
      </span>
      <div class="card-menu-wrap">
        <button class="card-more" type="button" aria-label="작업 메뉴" :aria-expanded="menuOpen" @click.stop="menuOpen = !menuOpen"><MoreHorizontal :size="18" /></button>
        <Transition name="card-menu">
          <div v-if="menuOpen" class="card-context-menu" @click.stop>
            <button v-if="job.status !== 'processing'" type="button" @click="menuOpen = false; $emit('delete')"><Trash2 :size="15" /> 작업 삭제</button>
            <span v-else class="menu-disabled-note">처리 완료 후 삭제 가능</span>
          </div>
        </Transition>
      </div>
    </div>

    <div class="request-block">
      <span class="request-label">의뢰번호</span>
      <h3>{{ job.request_numbers[0] }}</h3>
      <p v-if="job.request_numbers.length > 1">외 {{ job.request_numbers.length - 1 }}건을 세로 병합한 작업</p>
      <p v-else>단일 의뢰 데이터 분석 작업</p>
    </div>

    <div class="sample-meta">
      <span class="sample-badge">시료 {{ job.sample_count || '—' }}</span>
      <span><CalendarDays :size="14" /> {{ dateLabel(job.created_at) }}</span>
    </div>

    <div class="card-separator"></div>
    <div class="file-actions">
      <a
        class="file-button excel"
        :class="job.excel_state"
        :href="job.excel_path || '#'.trim()"
        :download="job.excel_state === 'ready' ? `${job.request_numbers[0]}_analysis.xlsx` : null"
        :aria-label="fileLabel('excel')"
        @click="fileClick($event, 'excel')"
      >
        <span class="file-icon-wrap">
          <LoaderCircle v-if="job.excel_state === 'processing'" class="spinning" :size="22" />
          <AlertTriangle v-else-if="job.excel_state === 'error'" :size="21" />
          <FileSpreadsheet v-else :size="22" />
        </span>
        <span><strong>Excel</strong><small>{{ fileLabel('excel').replace('Excel ', '') }}</small></span>
      </a>
      <a
        class="file-button report"
        :class="job.report_state"
        :href="job.report_path || '#'.trim()"
        :download="job.report_state === 'ready' ? `${job.request_numbers[0]}_report.html` : null"
        :aria-label="fileLabel('report')"
        @click="fileClick($event, 'report')"
      >
        <span class="file-icon-wrap">
          <LoaderCircle v-if="job.report_state === 'processing'" class="spinning" :size="22" />
          <AlertTriangle v-else-if="job.report_state === 'error'" :size="21" />
          <FileText v-else :size="22" />
        </span>
        <span><strong>Report</strong><small>{{ fileLabel('report').replace('Report ', '') }}</small></span>
      </a>
    </div>
  </article>
</template>
