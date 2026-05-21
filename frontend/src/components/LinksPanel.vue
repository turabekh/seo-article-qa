<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-overline text-grey-7 q-mb-sm">
        Links <span class="text-grey-6">({{ links.length }})</span>
      </div>
      <div v-if="links.length === 0" class="text-grey-6 text-caption">No links detected.</div>
      <q-list v-else separator>
        <q-item v-for="(link, i) in links" :key="i" class="q-py-sm">
          <q-item-section>
            <q-item-label class="text-weight-medium">{{ link.text }}</q-item-label>
            <q-item-label caption class="ellipsis text-grey-7">{{ link.href }}</q-item-label>
          </q-item-section>
          <q-item-section side>
            <q-badge :color="link.is_product ? 'negative' : 'grey-6'">
              {{ link.is_product ? 'Product' : 'External' }}
            </q-badge>
          </q-item-section>
        </q-item>
      </q-list>
    </q-card-section>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()
const links = computed(() => store.article?.links || [])
</script>