<script setup>
import { computed, ref } from 'vue'
import { ArrowDown, FileOutput, Info, Layers3, Plus, Trash2, X } from '@lucide/vue'

defineProps({ analysis: { type: Object, required: true } })
const emit = defineEmits(['close', 'create'])

function initialRequestNumber() {
  const now = new Date()
  const date = `${now.getFullYear()}${String(now.getMonth() + 1).padStart(2, '0')}${String(now.getDate()).padStart(2, '0')}`
  return `N${date}_${String(Math.floor(Math.random() * 10000)).padStart(4, '0')}`
}

const requestNumbers = ref([initialRequestNumber()])
const saving = ref(false)
const error = ref('')
const requestPattern = /^N\d{8}_\d{4}$/
const validCount = computed(() => requestNumbers.value.filter((number) => requestPattern.test(number.trim().toUpperCase())).length)

function addRequestNumber() {
  requestNumbers.value.push('')
}

function removeRequestNumber(index) {
  if (requestNumbers.value.length > 1) requestNumbers.value.splice(index, 1)
}

function submit() {
  const normalized = requestNumbers.value.map((number) => number.trim().toUpperCase())
  if (normalized.some((number) => !requestPattern.test(number))) {
    error.value = '모든 의뢰번호를 N20260812_1542 형식으로 입력해주세요.'
    return
  }
  if (new Set(normalized).size !== normalized.length) {
    error.value = '중복된 의뢰번호를 제거해주세요.'
    return
  }
  error.value = ''
  saving.value = true
  emit('create', normalized, (submitError) => {
    saving.value = false
    if (submitError) error.value = submitError.message
  })
}
</script>

<template>
  <div class="modal-backdrop" @mousedown.self="$emit('close')">
    <section class="modal-window create-modal" role="dialog" aria-modal="true" aria-label="분석 레포트 생성">
      <header class="modal-header">
        <div class="modal-title-group">
          <span class="modal-title-icon"><FileOutput :size="21" /></span>
          <div><span class="modal-kicker">NEW REPORT</span><h2>분석 레포트 생성</h2></div>
        </div>
        <button class="modal-close" type="button" aria-label="닫기" @click="$emit('close')"><X :size="21" /></button>
      </header>

      <div class="create-modal-body">
        <div class="selected-analysis-box">
          <div><span>선택된 분석 종류</span><strong>{{ analysis.name }}</strong></div>
          <span class="function-chip">transform <i></i> {{ analysis.report_code ? '+ report' : '' }}</span>
        </div>

        <div class="request-list-heading">
          <div><h3>의뢰번호</h3><p>처리할 의뢰번호를 입력해주세요.</p></div>
          <span>{{ validCount }} / {{ requestNumbers.length }} 입력 완료</span>
        </div>

        <div class="request-list">
          <div v-for="(_, index) in requestNumbers" :key="index" class="request-input-row">
            <span class="request-index">{{ String(index + 1).padStart(2, '0') }}</span>
            <div class="request-input-wrap">
              <label :for="`request-${index}`">의뢰번호 {{ index + 1 }}</label>
              <input :id="`request-${index}`" v-model="requestNumbers[index]" type="text" placeholder="N20260812_1542" @input="requestNumbers[index] = requestNumbers[index].toUpperCase()" />
            </div>
            <span v-if="requestPattern.test(requestNumbers[index])" class="valid-indicator">확인</span>
            <button type="button" class="remove-request" :disabled="requestNumbers.length === 1" aria-label="의뢰번호 제거" @click="removeRequestNumber(index)"><Trash2 :size="17" /></button>
          </div>
        </div>

        <button class="add-request-button" type="button" :disabled="requestNumbers.length >= 20" @click="addRequestNumber">
          <Plus :size="17" /> 의뢰번호 추가
        </button>

        <div class="merge-flow">
          <div class="merge-icon"><Layers3 :size="20" /></div>
          <div><strong>{{ requestNumbers.length > 1 ? `${requestNumbers.length}개 데이터를 Vertical Merge` : '단일 데이터 바로 처리' }}</strong><p>{{ requestNumbers.length > 1 ? '입력 순서대로 행을 합친 후 transform 함수를 적용합니다.' : '데이터를 불러온 뒤 transform 함수를 바로 적용합니다.' }}</p></div>
          <ArrowDown :size="18" />
          <div class="output-pills"><span>Excel</span><span v-if="analysis.report_code">HTML Report</span></div>
        </div>
      </div>

      <div v-if="error" class="modal-error"><Info :size="16" /> {{ error }}</div>
      <footer class="modal-footer">
        <span><Info :size="15" /> 등록 후 생성 작업은 백그라운드에서 진행됩니다.</span>
        <div><button class="ghost-action" type="button" @click="$emit('close')">취소</button><button class="primary-action" type="button" :disabled="saving" @click="submit">{{ saving ? '작업 등록 중…' : '레포트 생성 시작' }}</button></div>
      </footer>
    </section>
  </div>
</template>
