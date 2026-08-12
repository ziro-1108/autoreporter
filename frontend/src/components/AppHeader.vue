<script setup>
import { Plus } from '@lucide/vue'

defineEmits(['register'])
</script>

<template>
  <header class="topbar">
    <div class="brand" aria-label="Auto Reporter 홈">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i></span>
      <span class="brand-name">Auto Reporter</span>
      <span class="brand-divider"></span>
      <span class="brand-caption">Analysis automation</span>
    </div>
    <div class="header-actions">
      <span class="server-status"><i></i> SERVER ONLINE</span>
      <button class="primary-action register-button" type="button" @click="$emit('register')">
        <Plus :size="18" stroke-width="2.6" />
        분석 종류 등록
      </button>
    </div>
  </header>
</template>
