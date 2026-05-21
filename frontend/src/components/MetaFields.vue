<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-overline text-grey-7 q-mb-sm">Meta Fields</div>

      <q-input
        :model-value="article.meta_title"
        outlined
        dense
        label="Meta Title"
        :hint="counterHint(article.meta_title.length, 30, 65)"
        :error="article.meta_title.length === 0"
        @update:model-value="store.updateMetaTitle"
      />

      <q-input
        :model-value="article.meta_description"
        outlined
        dense
        type="textarea"
        autogrow
        label="Meta Description"
        class="q-mt-md"
        :hint="counterHint(article.meta_description.length, 70, 160)"
        :error="article.meta_description.length === 0"
        @update:model-value="store.updateMetaDescription"
      />

      <q-input
        :model-value="article.article_title"
        outlined
        dense
        label="Article Title (H1)"
        class="q-mt-md"
        :error="article.article_title.length === 0"
        @update:model-value="store.updateArticleTitle"
      />
    </q-card-section>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()
const article = computed(() => store.article)

function counterHint (n, min, max) {
  const range = `recommended ${min}–${max}`
  if (n === 0) return `0 characters · ${range}`
  if (n < min) return `${n} characters · under ${min} · ${range}`
  if (n > max) return `${n} characters · over ${max} · ${range}`
  return `${n} characters · ${range}`
}
</script>