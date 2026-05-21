<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-overline text-grey-7 q-mb-sm">Quality Checks</div>
      <q-list separator>
        <q-item v-for="check in store.checks" :key="check.key" class="q-py-sm">
          <q-item-section avatar top>
            <q-avatar size="24px" :color="colorOf(check.status)" text-color="white">
              <q-icon :name="iconOf(check.status)" size="16px" />
            </q-avatar>
          </q-item-section>
          <q-item-section>
            <q-item-label class="text-weight-medium">{{ check.label }}</q-item-label>
            <q-item-label caption>{{ check.detail }}</q-item-label>
            <q-item-label v-if="check.fix_hint" caption class="text-italic text-grey-6 q-mt-xs">
              → {{ check.fix_hint }}
            </q-item-label>
          </q-item-section>
        </q-item>
      </q-list>
    </q-card-section>
  </q-card>
</template>

<script setup>
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()

const colors = { pass: 'positive', warn: 'warning', fail: 'negative' }
const icons = { pass: 'check', warn: 'priority_high', fail: 'close' }

function colorOf (status) { return colors[status] || 'grey' }
function iconOf (status) { return icons[status] || 'help' }
</script>