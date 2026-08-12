<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { AlertCircle, CheckCircle2, LoaderCircle, Plus, RefreshCw } from '@lucide/vue'
import { api } from './api/client'
import AnalysisTypeModal from './components/AnalysisTypeModal.vue'
import AppHeader from './components/AppHeader.vue'
import CreateReportModal from './components/CreateReportModal.vue'
import DeleteConfirmModal from './components/DeleteConfirmModal.vue'
import ReportCard from './components/ReportCard.vue'
import Sidebar from './components/Sidebar.vue'
import UploadModal from './components/UploadModal.vue'

const analysisTypes = ref([])
const selectedId = ref(null)
const reports = ref([])
const loading = ref(true)
const reportsLoading = ref(false)
const connectionError = ref('')
const analysisModal = ref({ open: false, item: null })
const createModalOpen = ref(false)
const uploadModal = ref({ open: false, job: null, kind: '' })
const deleteModal = ref({ open: false, type: '', item: null })
const toast = ref(null)
let toastTimer
let pollTimer

const selectedAnalysis = computed(() =>
  analysisTypes.value.find((item) => item.id === selectedId.value),
)
const completedCount = computed(() => reports.value.filter((item) => item.status === 'success').length)
const issueCount = computed(() => reports.value.filter((item) => ['error', 'partial_error'].includes(item.status)).length)
const processingCount = computed(() => reports.value.filter((item) => item.status === 'processing').length)

function notify(message, type = 'success') {
  toast.value = { message, type }
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.value = null), 3600)
}

async function loadAnalysisTypes(preferredId = null) {
  loading.value = true
  connectionError.value = ''
  try {
    analysisTypes.value = await api.listAnalysisTypes()
    const candidate = preferredId || selectedId.value
    selectedId.value = analysisTypes.value.some((item) => item.id === candidate)
      ? candidate
      : analysisTypes.value[0]?.id ?? null
  } catch (error) {
    connectionError.value = error.message
  } finally {
    loading.value = false
  }
}

async function loadReports(silent = false) {
  if (!selectedId.value) {
    reports.value = []
    return
  }
  if (!silent) reportsLoading.value = true
  try {
    reports.value = await api.listReports(selectedId.value)
    connectionError.value = ''
  } catch (error) {
    connectionError.value = error.message
  } finally {
    reportsLoading.value = false
  }
}

async function saveAnalysis(payload, done) {
  const isEditing = Boolean(analysisModal.value.item)
  try {
    const saved = isEditing
      ? await api.updateAnalysisType(analysisModal.value.item.id, payload)
      : await api.createAnalysisType(payload)
    analysisModal.value = { open: false, item: null }
    await loadAnalysisTypes(saved.id)
    notify(isEditing ? '분석 종류가 수정되었습니다.' : '새 분석 종류가 등록되었습니다.')
    done?.()
  } catch (error) {
    done?.(error)
  }
}

async function createReport(requestNumbers, done) {
  try {
    await api.createReport({ analysis_type_id: selectedId.value, request_numbers: requestNumbers })
    createModalOpen.value = false
    await loadReports()
    notify('레포트 생성을 시작했습니다. 완료되면 카드가 갱신됩니다.')
    done?.()
  } catch (error) {
    done?.(error)
  }
}

function openUpload(job, kind) {
  uploadModal.value = { open: true, job, kind }
}

async function uploadReplacement(file, done) {
  const { job, kind } = uploadModal.value
  try {
    await api.uploadFile(job.id, kind, file)
    uploadModal.value = { open: false, job: null, kind: '' }
    await loadReports(true)
    notify(`${kind === 'excel' ? 'Excel' : 'HTML 레포트'} 파일을 업로드했습니다.`)
    done?.()
  } catch (error) {
    done?.(error)
  }
}

function requestAnalysisDelete(item) {
  analysisModal.value = { open: false, item: null }
  deleteModal.value = { open: true, type: 'analysis', item }
}

function requestReportDelete(job) {
  deleteModal.value = { open: true, type: 'report', item: job }
}

async function confirmDelete(done) {
  const { type, item } = deleteModal.value
  try {
    if (type === 'analysis') {
      await api.deleteAnalysisType(item.id)
      selectedId.value = null
      await loadAnalysisTypes()
      notify(`‘${item.name}’ 분석 종류를 삭제했습니다.`)
    } else {
      await api.deleteReport(item.id)
      await loadReports(true)
      notify(`${item.request_numbers[0]} 작업을 삭제했습니다.`)
    }
    deleteModal.value = { open: false, type: '', item: null }
    done?.()
  } catch (error) {
    done?.(error)
  }
}

watch(selectedId, () => loadReports())

onMounted(async () => {
  await loadAnalysisTypes()
  pollTimer = setInterval(() => {
    if (processingCount.value > 0) loadReports(true)
  }, 1600)
})

onBeforeUnmount(() => {
  clearInterval(pollTimer)
  clearTimeout(toastTimer)
})
</script>

<template>
  <div class="app-shell">
    <AppHeader @register="analysisModal = { open: true, item: null }" />

    <div class="workspace">
      <Sidebar
        :items="analysisTypes"
        :selected-id="selectedId"
        :loading="loading"
        @select="selectedId = $event"
        @edit="analysisModal = { open: true, item: $event }"
      />

      <main class="content-area">
        <div v-if="connectionError" class="connection-banner">
          <AlertCircle :size="18" />
          <span>서버에 연결하지 못했습니다. {{ connectionError }}</span>
          <button type="button" @click="loadAnalysisTypes()"><RefreshCw :size="15" /> 다시 시도</button>
        </div>

        <template v-if="selectedAnalysis">
          <section class="content-header">
            <div>
              <div class="eyebrow"><span></span> ANALYSIS WORKSPACE</div>
              <h1>{{ selectedAnalysis.name }}</h1>
              <p>{{ selectedAnalysis.description || '등록된 분석 함수를 이용해 Excel과 HTML 레포트를 생성합니다.' }}</p>
            </div>
            <button class="primary-action generate-button" type="button" @click="createModalOpen = true">
              <Plus :size="18" stroke-width="2.5" />
              분석 레포트 생성
            </button>
          </section>

          <section class="summary-row" aria-label="생성 현황">
            <div class="summary-item"><span class="summary-label">전체 작업</span><strong>{{ reports.length }}</strong></div>
            <div class="summary-divider"></div>
            <div class="summary-item"><span class="summary-dot success"></span><span class="summary-label">생성 완료</span><strong>{{ completedCount }}</strong></div>
            <div class="summary-divider"></div>
            <div class="summary-item"><span class="summary-dot processing"></span><span class="summary-label">처리 중</span><strong>{{ processingCount }}</strong></div>
            <div class="summary-divider"></div>
            <div class="summary-item"><span class="summary-dot error"></span><span class="summary-label">확인 필요</span><strong>{{ issueCount }}</strong></div>
            <button class="icon-text-button" type="button" :disabled="reportsLoading" @click="loadReports()">
              <RefreshCw :size="15" :class="{ spinning: reportsLoading }" /> 새로고침
            </button>
          </section>

          <section class="report-section">
            <div class="section-heading">
              <div>
                <h2>생성된 레포트</h2>
                <p>파일 아이콘을 눌러 결과를 다운로드하세요.</p>
              </div>
              <span class="file-guide"><span class="guide-swatch green"></span> Excel <span class="guide-swatch blue"></span> Report <span class="guide-swatch red"></span> 오류</span>
            </div>

            <div v-if="reportsLoading && !reports.length" class="center-state">
              <LoaderCircle class="spinning" :size="28" /><p>생성 내역을 불러오고 있습니다.</p>
            </div>
            <div v-else-if="reports.length" class="card-grid">
              <ReportCard
                v-for="job in reports"
                :key="job.id"
                :job="job"
                @upload="openUpload(job, $event)"
                @delete="requestReportDelete(job)"
              />
            </div>
            <div v-else class="empty-state">
              <div class="empty-icon"><CheckCircle2 :size="26" /></div>
              <h3>아직 생성된 레포트가 없습니다</h3>
              <p>의뢰번호를 등록하면 분석 결과 카드가 이곳에 표시됩니다.</p>
              <button class="secondary-action" type="button" @click="createModalOpen = true"><Plus :size="17" /> 첫 레포트 생성</button>
            </div>
          </section>
        </template>

        <div v-else-if="!loading" class="empty-state page-empty">
          <h3>분석 종류를 먼저 등록해주세요</h3>
          <p>transform 함수를 등록하면 레포트 생성을 시작할 수 있습니다.</p>
          <button class="primary-action" @click="analysisModal = { open: true, item: null }">분석 종류 등록</button>
        </div>
      </main>
    </div>

    <AnalysisTypeModal
      v-if="analysisModal.open"
      :item="analysisModal.item"
      @close="analysisModal = { open: false, item: null }"
      @save="saveAnalysis"
      @delete="requestAnalysisDelete"
    />
    <CreateReportModal
      v-if="createModalOpen"
      :analysis="selectedAnalysis"
      @close="createModalOpen = false"
      @create="createReport"
    />
    <UploadModal
      v-if="uploadModal.open"
      :job="uploadModal.job"
      :kind="uploadModal.kind"
      @close="uploadModal = { open: false, job: null, kind: '' }"
      @upload="uploadReplacement"
    />
    <DeleteConfirmModal
      v-if="deleteModal.open"
      :type="deleteModal.type"
      :item="deleteModal.item"
      @close="deleteModal = { open: false, type: '', item: null }"
      @confirm="confirmDelete"
    />

    <Transition name="toast">
      <div v-if="toast" class="toast-message" :class="toast.type">
        <CheckCircle2 v-if="toast.type === 'success'" :size="19" />
        <AlertCircle v-else :size="19" />
        {{ toast.message }}
      </div>
    </Transition>
  </div>
</template>
