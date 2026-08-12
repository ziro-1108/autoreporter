<script setup>
import { computed, ref } from 'vue'
import { AlertTriangle, Info, Trash2, X } from '@lucide/vue'

const props = defineProps({
  type: { type: String, required: true },
  item: { type: Object, required: true },
})
const emit = defineEmits(['close', 'confirm'])
const deleting = ref(false)
const error = ref('')

const isAnalysis = computed(() => props.type === 'analysis')
const title = computed(() => isAnalysis.value ? '분석 종류를 삭제할까요?' : '레포트 작업을 삭제할까요?')
const subject = computed(() => isAnalysis.value ? props.item.name : props.item.request_numbers.join(', '))
const description = computed(() => isAnalysis.value
  ? '등록된 함수, 생성된 모든 레포트와 저장 파일이 함께 삭제됩니다.'
  : '이 카드와 연결된 Excel·HTML 파일이 Storage에서 함께 삭제됩니다.')

function confirm() {
  deleting.value = true
  error.value = ''
  emit('confirm', (submitError) => {
    deleting.value = false
    if (submitError) error.value = submitError.message
  })
}
</script>

<template>
  <div class="modal-backdrop delete-backdrop" @mousedown.self="$emit('close')">
    <section class="modal-window delete-modal" role="alertdialog" aria-modal="true" aria-label="삭제 확인">
      <header class="modal-header">
        <div class="modal-title-group">
          <span class="modal-title-icon error"><Trash2 :size="20" /></span>
          <div><span class="modal-kicker">DELETE CONFIRMATION</span><h2>{{ title }}</h2></div>
        </div>
        <button class="modal-close" type="button" aria-label="닫기" @click="$emit('close')"><X :size="21" /></button>
      </header>

      <div class="delete-modal-body">
        <div class="delete-warning-icon"><AlertTriangle :size="25" /></div>
        <div class="delete-copy">
          <strong>{{ subject }}</strong>
          <p>{{ description }}</p>
        </div>
        <div class="delete-permanent-note"><Info :size="15" /><span>삭제된 데이터와 파일은 복구할 수 없습니다.</span></div>
      </div>

      <div v-if="error" class="modal-error"><Info :size="16" /> {{ error }}</div>
      <footer class="modal-footer delete-footer">
        <span>삭제 대상을 다시 확인해주세요.</span>
        <div>
          <button class="ghost-action" type="button" @click="$emit('close')">취소</button>
          <button class="destructive-action" type="button" :disabled="deleting" @click="confirm"><Trash2 :size="15" /> {{ deleting ? '삭제 중…' : '영구 삭제' }}</button>
        </div>
      </footer>
    </section>
  </div>
</template>
