<script setup>
import { FileCode2, Pencil, Sparkles } from '@lucide/vue'

defineProps({
  items: { type: Array, default: () => [] },
  selectedId: { type: Number, default: null },
  loading: Boolean,
})
defineEmits(['select', 'edit'])
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-heading">
      <div>
        <p class="sidebar-kicker">MY WORKSPACE</p>
        <h2>분석 종류</h2>
      </div>
      <span class="count-badge">{{ items.length }}</span>
    </div>

    <nav class="analysis-menu" aria-label="분석 종류">
      <template v-if="loading">
        <div v-for="n in 3" :key="n" class="menu-skeleton"><i></i><span></span></div>
      </template>
      <button
        v-for="item in items"
        v-else
        :key="item.id"
        type="button"
        class="analysis-menu-item"
        :class="{ active: item.id === selectedId }"
        @click="$emit('select', item.id)"
      >
        <span class="menu-icon"><FileCode2 :size="18" /></span>
        <span class="menu-copy">
          <strong>{{ item.name }}</strong>
          <small>{{ item.report_code ? 'Excel · Report' : 'Excel only' }}</small>
        </span>
        <span
          class="edit-button"
          role="button"
          tabindex="0"
          :aria-label="`${item.name} 수정`"
          @click.stop="$emit('edit', item)"
          @keydown.enter.stop="$emit('edit', item)"
        >
          <Pencil :size="15" />
        </span>
      </button>
    </nav>

    <div class="sidebar-note">
      <span class="note-icon"><Sparkles :size="17" /></span>
      <div><strong>자동 생성 준비 완료</strong><p>등록한 Python 함수는 작업별 데이터에 자동 적용됩니다.</p></div>
    </div>
  </aside>
</template>
