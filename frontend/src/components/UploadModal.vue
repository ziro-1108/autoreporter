<script setup>
import { computed, ref } from 'vue'
import { AlertTriangle, FileUp, Info, UploadCloud, X } from '@lucide/vue'

const props = defineProps({
  job: { type: Object, required: true },
  kind: { type: String, required: true },
})
const emit = defineEmits(['close', 'upload'])
const file = ref(null)
const uploading = ref(false)
const error = ref('')
const input = ref(null)
const isDragging = ref(false)

const fileTypeLabel = computed(() => (props.kind === 'excel' ? 'Excel 파일' : 'HTML 레포트'))
const accept = computed(() => (props.kind === 'excel' ? '.xlsx,.xls' : '.html,.htm'))
const serverError = computed(() => props.job[`${props.kind}_error`] || '파일 생성 과정에서 오류가 발생했습니다.')

function selectFile(candidate) {
  if (candidate) file.value = candidate
}

function drop(event) {
  isDragging.value = false
  selectFile(event.dataTransfer.files?.[0])
}

function submit() {
  if (!file.value) {
    error.value = '업로드할 파일을 선택해주세요.'
    return
  }
  uploading.value = true
  error.value = ''
  emit('upload', file.value, (submitError) => {
    uploading.value = false
    if (submitError) error.value = submitError.message
  })
}
</script>

<template>
  <div class="modal-backdrop" @mousedown.self="$emit('close')">
    <section class="modal-window upload-modal" role="dialog" aria-modal="true" aria-label="파일 직접 업로드">
      <header class="modal-header">
        <div class="modal-title-group">
          <span class="modal-title-icon error"><FileUp :size="21" /></span>
          <div><span class="modal-kicker">MANUAL UPLOAD</span><h2>{{ fileTypeLabel }} 직접 업로드</h2></div>
        </div>
        <button class="modal-close" type="button" aria-label="닫기" @click="$emit('close')"><X :size="21" /></button>
      </header>

      <div class="upload-modal-body">
        <div class="generation-error-box">
          <AlertTriangle :size="19" />
          <div><strong>자동 생성에 실패했습니다</strong><p>{{ serverError }}</p></div>
        </div>
        <div class="upload-job-meta"><span>의뢰번호</span><strong>{{ job.request_numbers.join(', ') }}</strong></div>
        <input ref="input" class="visually-hidden" type="file" :accept="accept" @change="selectFile($event.target.files?.[0])" />
        <button
          type="button"
          class="drop-zone"
          :class="{ dragging: isDragging, selected: file }"
          @click="input.click()"
          @dragover.prevent="isDragging = true"
          @dragleave.prevent="isDragging = false"
          @drop.prevent="drop"
        >
          <span class="upload-cloud"><UploadCloud :size="27" /></span>
          <strong>{{ file ? file.name : `${fileTypeLabel}을 여기에 끌어다 놓으세요` }}</strong>
          <p>{{ file ? `${(file.size / 1024).toFixed(1)} KB · 업로드 준비 완료` : '또는 클릭하여 로컬 파일 선택' }}</p>
          <small>지원 형식: {{ kind === 'excel' ? '.xlsx, .xls' : '.html, .htm' }}</small>
        </button>
      </div>

      <div v-if="error" class="modal-error"><Info :size="16" /> {{ error }}</div>
      <footer class="modal-footer">
        <span><Info :size="15" /> 업로드한 파일은 기존 생성 경로에 안전하게 저장됩니다.</span>
        <div><button class="ghost-action" type="button" @click="$emit('close')">취소</button><button class="primary-action" type="button" :disabled="uploading || !file" @click="submit">{{ uploading ? '업로드 중…' : '파일 업로드' }}</button></div>
      </footer>
    </section>
  </div>
</template>
