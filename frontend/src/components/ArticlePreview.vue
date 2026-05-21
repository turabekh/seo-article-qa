<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-overline text-grey-7 q-mb-sm">Article Preview</div>
      <div class="preview" v-html="article.body_html" />
    </q-card-section>
  </q-card>
</template>

<script setup>
import { computed } from 'vue'
import { useArticleStore } from 'src/stores/article-store'

const store = useArticleStore()
const article = computed(() => store.article)
</script>

<style scoped>
.preview {
  max-height: 65vh;
  overflow-y: auto;
  padding-right: 8px;
  font-size: 15px;
  line-height: 1.6;
  color: #222;
}
.preview :deep(h1) { font-size: 26px; font-weight: 700; margin: 0 0 12px; }
.preview :deep(h2) { font-size: 20px; font-weight: 700; margin: 22px 0 10px; }
.preview :deep(h3) { font-size: 17px; font-weight: 600; margin: 18px 0 8px; }
.preview :deep(p) { margin: 0 0 12px; }
.preview :deep(ul), .preview :deep(ol) { margin: 0 0 12px 22px; }
.preview :deep(li) { margin-bottom: 4px; }
.preview :deep(a) { color: #c83a2e; text-decoration: underline; }
.preview :deep(img) {
  max-width: 100%;
  height: auto;
  margin: 12px 0;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
}
.preview :deep(table) { border-collapse: collapse; margin: 12px 0; font-size: 14px; }
.preview :deep(th), .preview :deep(td) { border: 1px solid #e0e0e0; padding: 6px 10px; text-align: left; }
.preview :deep(th) { background: #f7f5ee; font-weight: 600; }
</style>