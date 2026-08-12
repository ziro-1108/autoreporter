<script setup>
import { computed, reactive, ref } from 'vue'
import { Braces, Check, FileCode2, Info, Trash2, X } from '@lucide/vue'

const props = defineProps({ item: { type: Object, default: null } })
const emit = defineEmits(['close', 'save', 'delete'])

const defaultTransform = `def transform(df):
    result = df.copy()
    result["판정"] = result.apply(
        lambda row: "적합" if row["측정값"] <= row["기준값"] else "확인 필요",
        axis=1,
    )
    return result`

const defaultReport = `def report(df):
    table = df.to_html(index=False, border=0)
    return f"""<!doctype html>
<html lang="ko">
  <head><meta charset="utf-8"><title>분석 레포트</title></head>
  <body><h1>분석 결과</h1>{table}</body>
</html>"""`

const form = reactive({
  name: props.item?.name || '',
  description: props.item?.description || '',
  transform_code: props.item?.transform_code || defaultTransform,
  report_code: props.item?.report_code || '',
})
const activeTab = ref('transform')
const saving = ref(false)
const error = ref('')
const isEditing = computed(() => Boolean(props.item))

function insertReportTemplate() {
  form.report_code = defaultReport
}

function submit() {
  error.value = ''
  if (!form.name.trim()) {
    error.value = '분석 종류 이름을 입력해주세요.'
    return
  }
  if (!form.transform_code.includes('def transform')) {
    activeTab.value = 'transform'
    error.value = 'transform 함수는 필수입니다.'
    return
  }
  saving.value = true
  emit('save', { ...form, report_code: form.report_code.trim() || null }, (submitError) => {
    saving.value = false
    if (submitError) error.value = submitError.message
  })
}
</script>

<template>
  <div class="modal-backdrop" @mousedown.self="$emit('close')">
    <section class="modal-window analysis-modal" role="dialog" aria-modal="true" :aria-label="isEditing ? '분석 종류 수정' : '분석 종류 등록'">
      <header class="modal-header">
        <div class="modal-title-group">
          <span class="modal-title-icon"><FileCode2 :size="21" /></span>
          <div>
            <span class="modal-kicker">ANALYSIS TYPE</span>
            <h2>{{ isEditing ? '분석 종류 수정' : '새 분석 종류 등록' }}</h2>
          </div>
        </div>
        <button class="modal-close" type="button" aria-label="닫기" @click="$emit('close')"><X :size="21" /></button>
      </header>

      <div class="analysis-modal-body">
        <div class="form-column metadata-column">
          <div class="field-group">
            <label for="analysis-name">분석 종류 이름 <em>필수</em></label>
            <input id="analysis-name" v-model="form.name" type="text" placeholder="예: 수질 정기 분석" maxlength="80" />
            <small>{{ form.name.length }}/80</small>
          </div>
          <div class="field-group">
            <label for="analysis-description">설명 <span>선택</span></label>
            <textarea id="analysis-description" v-model="form.description" rows="4" placeholder="분석 목적과 대상 데이터를 간단히 설명해주세요."></textarea>
          </div>

          <div class="data-contract">
            <div class="contract-heading"><Braces :size="17" /><strong>입력 DataFrame 컬럼</strong></div>
            <div class="column-tags">
              <code>의뢰번호</code><code>시료번호</code><code>분석항목</code><code>측정값</code><code>단위</code><code>기준값</code>
            </div>
            <p>여러 의뢰번호는 이 스키마로 세로 병합된 뒤 함수에 전달됩니다.</p>
          </div>
        </div>

        <div class="code-column">
          <div class="code-tabs" role="tablist">
            <button :class="{ active: activeTab === 'transform' }" type="button" @click="activeTab = 'transform'">
              transform.py <span class="required-dot"></span><small>필수</small>
            </button>
            <button :class="{ active: activeTab === 'report' }" type="button" @click="activeTab = 'report'">
              report.py <small>선택</small>
            </button>
          </div>
          <div class="editor-shell">
            <div class="editor-toolbar">
              <span><i class="dot red"></i><i class="dot yellow"></i><i class="dot green"></i></span>
              <span>Python 3 · pandas as pd</span>
            </div>
            <textarea
              v-if="activeTab === 'transform'"
              v-model="form.transform_code"
              class="code-editor"
              spellcheck="false"
              aria-label="transform 함수 코드"
            ></textarea>
            <div v-else class="report-editor-wrap">
              <button v-if="!form.report_code" class="template-button" type="button" @click="insertReportTemplate">기본 report 함수 불러오기</button>
              <textarea v-model="form.report_code" class="code-editor" spellcheck="false" aria-label="report 함수 코드" placeholder="# 선택 사항입니다.&#10;# def report(df)는 HTML 문자열을 반환해야 합니다."></textarea>
            </div>
            <div class="editor-status"><Check :size="13" /> pandas는 <code>pd</code>로 미리 제공됩니다. import는 필요하지 않습니다.</div>
          </div>
        </div>
      </div>

      <div v-if="error" class="modal-error"><Info :size="16" /> {{ error }}</div>
      <footer class="modal-footer">
        <button v-if="isEditing" class="danger-text-action" type="button" @click="$emit('delete', item)"><Trash2 :size="15" /> 분석 종류 삭제</button>
        <span v-else><Info :size="15" /> 저장 시 함수 이름과 Python 문법을 검사합니다.</span>
        <div>
          <button class="ghost-action" type="button" @click="$emit('close')">취소</button>
          <button class="primary-action" type="button" :disabled="saving" @click="submit">{{ saving ? '검사 및 저장 중…' : isEditing ? '변경사항 저장' : '분석 종류 등록' }}</button>
        </div>
      </footer>
    </section>
  </div>
</template>
